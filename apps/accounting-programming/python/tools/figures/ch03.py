"""第 3 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter03.plot import plot_trial_balance

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch03-trial-balance": lambda: plot_trial_balance(800_000, 1_200_000),
}
