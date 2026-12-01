"""第 18 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter18.plot import plot_efficient_frontier, plot_security_market_line

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch18-efficient-frontier": lambda: plot_efficient_frontier(0.02),
    "ch18-security-market-line": lambda: plot_security_market_line(0.02, 0.08, 1.3),
}
