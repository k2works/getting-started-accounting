"""第 9 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter09.plot import plot_npv_profile

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch09-npv-profile": lambda: plot_npv_profile(2_000_000, 600_000, 0.12),
}
