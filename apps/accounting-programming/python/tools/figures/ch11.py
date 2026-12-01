"""第 11 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter11.plot import plot_operating_cf

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch11-operating-cf": lambda: plot_operating_cf(2_000, -1_000, 500),
}
