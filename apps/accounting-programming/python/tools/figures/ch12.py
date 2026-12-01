"""第 12 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter12.plot import plot_roe_decomposition

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch12-roe-decomposition": lambda: plot_roe_decomposition(0.08, 1.5, 2.5),
}
