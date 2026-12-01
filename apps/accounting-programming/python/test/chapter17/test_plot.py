import matplotlib.pyplot as plt
import numpy as np

from lib.chapter17.plot import plot_goodwill


def test_親会社の持分とのれんと非支配株主持分を棒にする() -> None:
    plt.close("all")
    (ax,) = plot_goodwill(700, 80).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Parent share",
        "Goodwill",
        "Non-controlling\ninterest",
    ]
    assert [bar.get_height() for bar in ax.containers[0]] == [560, 140, 140]
    assert np.asarray(ax.lines[0].get_ydata()).tolist() == [0, 0]
    assert plt.get_fignums() == []


def test_取得原価が低いと負ののれんは0より下に伸びる() -> None:
    (ax,) = plot_goodwill(0, 100).axes
    assert [bar.get_height() for bar in ax.containers[0]] == [700, -700, 0]
