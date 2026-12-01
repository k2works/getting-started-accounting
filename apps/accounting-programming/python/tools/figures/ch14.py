"""第 14 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter14.plot import plot_costing_profits

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch14-costing-profits": lambda: plot_costing_profits(1_500, 60),
}
