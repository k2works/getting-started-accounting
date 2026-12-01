"""第 15 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter15.plot import plot_material_variance

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch15-material-variance": lambda: plot_material_variance(95, 1_100),
}
