"""第 10 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter10.plot import plot_internal_rates

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch10-internal-rates": lambda: plot_internal_rates(1_000, 800, 500),
}
