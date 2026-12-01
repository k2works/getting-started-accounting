"""第 1 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter01.plot import plot_balance_sheet

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch01-balance-sheet": lambda: plot_balance_sheet(1_500_000, 900_000),
}
