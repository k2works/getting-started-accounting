"""第 19 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter19.plot import plot_dividend_discount

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch19-dividend-discount": lambda: plot_dividend_discount(60, 0.10, 0.04),
}
