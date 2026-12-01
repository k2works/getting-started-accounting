"""第 16 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter16.plot import plot_tax_effect

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch16-tax-effect": lambda: plot_tax_effect(500, 200, 40),
}
