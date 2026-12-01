"""第 2 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter02.plot import plot_profits

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch02-profits": lambda: plot_profits(8_000_000, 4_500_000, 2_000_000, 300_000),
}
