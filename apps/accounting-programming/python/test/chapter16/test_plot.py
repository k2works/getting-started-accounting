import matplotlib.pyplot as plt
import numpy as np

from lib.chapter16.plot import plot_tax_effect


def test_当期の税金と調整額と税金費用と利益に対する税金を並べる() -> None:
    plt.close("all")
    (ax,) = plot_tax_effect(200, 100, 30).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Current tax",
        "Deferred\nadjustment",
        "Tax expense",
        "Profit x rate",
    ]
    assert [bar.get_height() for bar in ax.containers[0]] == [390, -60, 330, 300]
    assert np.asarray(ax.lines[0].get_ydata()).tolist() == [0, 0]
    assert plt.get_fignums() == []


def test_差異がなければ税金費用は利益に税率を掛けた額() -> None:
    (ax,) = plot_tax_effect(0, 0, 40).axes
    assert [bar.get_height() for bar in ax.containers[0]] == [400, 0, 400, 400]
    # 図で使う会計の利益は 1,000
    (ax,) = plot_tax_effect(0, 0, 100).axes
    assert ax.containers[0][3].get_height() == 1_000
