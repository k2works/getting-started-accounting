import matplotlib.pyplot as plt
import numpy as np

from lib.chapter14.plot import plot_costing_profits


def test_直接原価計算と全部原価計算の利益を棒で比べる() -> None:
    plt.close("all")
    (ax,) = plot_costing_profits(1_000, 80).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Direct costing",
        "Absorption costing",
    ]
    assert [bar.get_height() for bar in ax.containers[0]] == [70_000, 110_000]
    assert ax.get_title() == "Produced 1,000, sold 800"
    assert np.asarray(ax.lines[0].get_ydata()).tolist() == [0, 0]
    assert plt.get_fignums() == []


def test_全部売れれば2本の棒は同じ高さで1円未満の販売量は切り捨てる() -> None:
    (ax,) = plot_costing_profits(1_000, 100).axes
    first, second = [bar.get_height() for bar in ax.containers[0]]
    assert first == second
    (ax,) = plot_costing_profits(101, 50).axes
    assert ax.get_title() == "Produced 101, sold 50"
