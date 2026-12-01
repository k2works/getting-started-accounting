"""第 20 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter20.plot import plot_option_profit

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch20-option-profit": lambda: plot_option_profit(130, 8),
}
