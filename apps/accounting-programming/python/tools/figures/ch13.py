"""第 13 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter13.plot import plot_liquidity

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch13-liquidity": lambda: plot_liquidity(5_000, 8_000, 6_000, 12_000),
}
