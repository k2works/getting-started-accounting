import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex

from lib.chapter11.plot import plot_operating_cf


def test_利益と調整から営業のキャッシュの小計までを棒で描く() -> None:
    plt.close("all")
    (ax,) = plot_operating_cf(4_000, 2_000, 1_500).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Pretax\nprofit",
        "Depreciation",
        "Other",
        "Receivables",
        "Inventories",
        "Payables",
        "Subtotal",
    ]
    # 第 2 期の利益 9,400、減価償却費 6,000、ほかの調整 100
    assert [bar.get_height() for bar in ax.containers[0]] == [
        9_400,
        6_000,
        100,
        -4_000,
        -2_000,
        1_500,
        11_000,
    ]
    assert plt.get_fignums() == []


def test_プラスと0は青でマイナスは赤で小計は灰色の棒にする() -> None:
    (ax,) = plot_operating_cf(1_000, 0, 500).axes
    colors = [to_hex(bar.get_facecolor()) for bar in ax.containers[0]]
    blue, red, gray = to_hex("tab:blue"), to_hex("tab:red"), to_hex("tab:gray")
    assert colors == [blue, blue, blue, red, blue, blue, gray]
    assert np.asarray(ax.lines[0].get_ydata()).tolist() == [0, 0]


def test_売上債権が減るとプラスの棒になる() -> None:
    (ax,) = plot_operating_cf(-1_000, 0, 0).axes
    heights = [bar.get_height() for bar in ax.containers[0]]
    assert heights[3] == 1_000
    assert heights[-1] == 16_500
