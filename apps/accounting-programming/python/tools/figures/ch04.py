"""第 4 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter04.plot import plot_book_values

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch04-depreciation": lambda: plot_book_values(3_000_000, 6),
}
