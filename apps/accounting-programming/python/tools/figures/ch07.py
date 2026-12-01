"""第 7 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter07.plot import plot_break_even

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch07-break-even": lambda: plot_break_even(1_500_000, 50, 4_000_000),
}
