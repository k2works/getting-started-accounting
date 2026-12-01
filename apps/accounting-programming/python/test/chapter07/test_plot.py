import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter07.plot import plot_break_even


def _lines(fig: Figure) -> dict[str, tuple[list[float], list[float]]]:
    """凡例の名前 -> (x の値, y の値)。"""
    (ax,) = fig.axes
    return {
        str(line.get_label()): (
            np.asarray(line.get_xdata()).tolist(),
            np.asarray(line.get_ydata()).tolist(),
        )
        for line in ax.lines
    }


def test_売上高と総費用と固定費の線を描く() -> None:
    lines = _lines(plot_break_even(900_000, 70, 5_000_000))
    # 横軸の右端は、実際の売上高と損益分岐点の大きい方の 1.2 倍
    assert lines["Sales"] == ([0, 6_000_000], [0, 6_000_000])
    assert lines["Total cost"] == ([0, 6_000_000], [900_000, 5_100_000])
    assert lines["Fixed cost"] == ([0, 6_000_000], [900_000, 900_000])


def test_損益分岐点に印を付けて実際の売上高に縦の線を引く() -> None:
    lines = _lines(plot_break_even(900_000, 70, 5_000_000))
    assert lines["Break-even"] == ([3_000_000], [3_000_000])
    assert lines["Actual sales"] == ([5_000_000, 5_000_000], [0, 6_000_000])


def test_損益分岐点が実際の売上高より右にあれば右端は損益分岐点で決まる() -> None:
    lines = _lines(plot_break_even(900_000, 70, 1_000_000))
    assert lines["Sales"][0] == [0, 3_600_000]


def test_右端の1円未満は切り捨てる() -> None:
    assert _lines(plot_break_even(900_000, 70, 5_000_001))["Sales"][0] == [0, 6_000_001]


def test_固定費も売上高も0でも描ける() -> None:
    (ax,) = plot_break_even(0, 70, 0).axes
    assert ax.get_xlim() == (0, 1)
    assert ax.get_ylim() == (0, 1)


def test_軸は0から始まり右端と上端がそろう() -> None:
    (ax,) = plot_break_even(900_000, 70, 5_000_000).axes
    assert ax.get_xlim() == (0, 6_000_000)
    assert ax.get_ylim() == (0, 6_000_000)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_break_even(900_000, 70, 5_000_000)
    assert plt.get_fignums() == []
