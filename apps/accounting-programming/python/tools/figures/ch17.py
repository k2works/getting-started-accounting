"""第 17 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter17.plot import plot_goodwill

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch17-goodwill": lambda: plot_goodwill(900, 60),
}
