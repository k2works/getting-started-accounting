"""第 5 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter05.plot import plot_legal_reserve

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch05-legal-reserve": lambda: plot_legal_reserve(2_000_000, 20_000_000, 4_900_000),
}
