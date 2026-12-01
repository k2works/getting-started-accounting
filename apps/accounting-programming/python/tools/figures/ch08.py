"""第 8 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter08.plot import plot_portfolio

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch08-portfolio": lambda: plot_portfolio(0.3, 0.7),
}
