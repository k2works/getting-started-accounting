import matplotlib.pyplot as plt
import numpy as np

from lib.chapter04.plot import plot_book_values


def test_定額法と定率法の帳簿価額を線で比べる() -> None:
    plt.close("all")
    (ax,) = plot_book_values(1_000_000, 5).axes
    lines = {
        str(line.get_label()): np.asarray(line.get_ydata()).tolist()
        for line in ax.lines
    }
    assert lines["Straight-line"] == [
        1_000_000,
        800_000,
        600_000,
        400_000,
        200_000,
        0,
    ]
    # 償却率は 2 ÷ 5 年 = 0.400
    assert lines["Declining-balance"][:3] == [1_000_000, 600_000, 360_000]
    assert np.asarray(ax.lines[0].get_xdata()).tolist() == [0, 1, 2, 3, 4, 5]
    assert ax.get_ylim()[0] == 0
    assert plt.get_fignums() == []


def test_定率法の償却率は2割る耐用年数を千分率で切り捨てる() -> None:
    # 2 ÷ 3 年は 0.666…。千分率の 666 を使う
    (ax,) = plot_book_values(3_000_000, 3).axes
    declining = np.asarray(ax.lines[1].get_ydata()).tolist()
    assert declining[:2] == [3_000_000, 3_000_000 - 1_998_000]
