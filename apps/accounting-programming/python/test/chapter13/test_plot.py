import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter13.plot import plot_liquidity


def test_流動比率と当座比率を棒にして1の線を引く() -> None:
    plt.close("all")
    (ax,) = plot_liquidity(3_000, 5_000, 4_000, 8_000).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Current ratio",
        "Quick ratio",
    ]
    assert [bar.get_height() for bar in ax.containers[0]] == pytest.approx([1.5, 1.0])
    assert np.asarray(ax.lines[0].get_ydata()).tolist() == [1, 1]
    assert ax.get_ylim() == (0, pytest.approx(1.5 * 1.2))
    assert plt.get_fignums() == []


def test_比率が小さくても1の線が見える() -> None:
    (ax,) = plot_liquidity(0, 0, 0, 1_000).axes
    assert ax.get_ylim() == (0, pytest.approx(1.2))


def test_流動負債が1でも比率を計算する() -> None:
    (ax,) = plot_liquidity(2, 0, 0, 1).axes
    assert [bar.get_height() for bar in ax.containers[0]] == pytest.approx([2, 2])


def test_流動負債が0なら計算できないと表示する() -> None:
    (ax,) = plot_liquidity(100, 0, 0, 0).axes
    assert [bar.get_height() for bar in ax.containers[0]] == [0, 0]
    assert ax.get_title() == "Not defined: no current liabilities"
