import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex

from lib.chapter15.plot import plot_material_variance


def test_価格差異と数量差異と合計を棒にして不利は赤で有利は青にする() -> None:
    plt.close("all")
    (ax,) = plot_material_variance(110, 950).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Price",
        "Quantity",
        "Total",
    ]
    bars = ax.containers[0]
    assert [bar.get_height() for bar in bars] == [9_500, -5_000, 4_500]
    red, blue = to_hex("tab:red"), to_hex("tab:blue")
    assert [to_hex(bar.get_facecolor()) for bar in bars] == [red, blue, red]
    assert np.asarray(ax.lines[0].get_ydata()).tolist() == [0, 0]
    assert plt.get_fignums() == []


def test_1円の不利差異も赤にする() -> None:
    (ax,) = plot_material_variance(101, 1).axes
    assert to_hex(ax.containers[0][0].get_facecolor()) == to_hex("tab:red")


def test_差異が0なら青にする() -> None:
    (ax,) = plot_material_variance(100, 1_000).axes
    colors = {to_hex(bar.get_facecolor()) for bar in ax.containers[0]}
    assert colors == {to_hex("tab:blue")}
