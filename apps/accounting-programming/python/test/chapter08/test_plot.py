import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter08.plot import plot_portfolio


def test_組入比率を0から1まで変えた曲線を描く() -> None:
    plt.close("all")
    (ax,) = plot_portfolio(0.0, 0.5).axes
    curve = ax.lines[0]
    x = np.asarray(curve.get_xdata())
    y = np.asarray(curve.get_ydata())
    assert len(x) == 101
    # 左端の組入比率 0 は資産 B、右端の 1 は資産 A
    assert (x[0], y[0]) == pytest.approx((0.10, 0.04))
    assert (x[-1], y[-1]) == pytest.approx((0.20, 0.10))
    assert (x[50], y[50]) == pytest.approx(((0.01 + 0.0025) ** 0.5, 0.07))
    assert plt.get_fignums() == []


def test_2つの資産と今の組入比率に印を付ける() -> None:
    (ax,) = plot_portfolio(1.0, 0.3).axes
    points = {
        str(line.get_label()): (
            float(np.asarray(line.get_xdata())[0]),
            float(np.asarray(line.get_ydata())[0]),
        )
        for line in ax.lines[1:]
    }
    assert points["Asset A"] == pytest.approx((0.20, 0.10))
    assert points["Asset B"] == pytest.approx((0.10, 0.04))
    assert points["Portfolio"] == pytest.approx((0.13, 0.058))
    assert ax.get_xlim() == (0, 0.22)
    assert ax.get_ylim() == (0, 0.12)


def test_相関係数がマイナス1なら曲線はリスク0の近くを通る() -> None:
    (ax,) = plot_portfolio(-1.0, 0.5).axes
    assert min(np.asarray(ax.lines[0].get_xdata())) == pytest.approx(0.0, abs=0.003)
