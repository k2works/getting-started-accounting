import itertools

import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter19.plot import plot_dividend_discount

UNDEFINED = "Not defined: growth >= cost of equity"


def test_成長率を変えた理論株価の曲線と選んだ点を描く() -> None:
    plt.close("all")
    (ax,) = plot_dividend_discount(50, 0.08, 0.03).axes
    curve, point = ax.lines
    growths = np.asarray(curve.get_xdata())
    assert len(growths) == 50
    assert (growths[0], growths[-1]) == pytest.approx((0.0, 0.075))
    assert np.asarray(curve.get_ydata())[0] == pytest.approx(625)
    assert np.asarray(point.get_xdata()).tolist() == [0.03]
    assert np.asarray(point.get_ydata()).tolist() == pytest.approx([1_000])
    assert ax.get_title() == "Price: 1,000"
    assert ax.get_xlim() == (0, 0.10)
    assert plt.get_fignums() == []


def test_曲線の右端は成長率の上限を超えない() -> None:
    (ax,) = plot_dividend_discount(50, 0.15, 0.03).axes
    assert np.asarray(ax.lines[0].get_xdata())[-1] == pytest.approx(0.10)


def test_スライダーの全部の組合せで割引率が成長率以下なら計算できないと表示する() -> (
    None
):
    # スライダーの刻みと同じく、最小値に刻みを足して値を作る
    rates = [0.03 + k * 0.01 for k in range(13)]
    growths = [k * 0.01 for k in range(11)]
    for rate, growth in itertools.product(rates, growths):
        fig = plot_dividend_discount(50, rate, growth)
        (ax,) = fig.axes
        undefined = round(growth * 100) >= round(rate * 100)
        assert (ax.get_title() == UNDEFINED) == undefined, (rate, growth)
        # 計算できないときは、点を描かない
        assert len(ax.lines) == (1 if undefined else 2), (rate, growth)
        assert np.isfinite(np.asarray(ax.lines[0].get_ydata())).all()
