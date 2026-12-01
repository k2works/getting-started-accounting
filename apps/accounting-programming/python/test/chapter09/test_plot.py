import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter09.plot import plot_npv_profile
from lib.chapter09.time_value import net_present_value


def test_割引率を0から30パーセントまで変えた正味現在価値の曲線を描く() -> None:
    plt.close("all")
    (ax,) = plot_npv_profile(1_000, 300, 0.10).axes
    curve = ax.lines[0]
    rates = np.asarray(curve.get_xdata())
    values = np.asarray(curve.get_ydata())
    assert len(rates) == 61
    assert (rates[0], rates[-1]) == pytest.approx((0.0, 0.30))
    # 5 年間の受け取り
    assert values[0] == pytest.approx(500)
    assert values[-1] == pytest.approx(net_present_value(0.30, [-1_000] + [300] * 5))
    assert plt.get_fignums() == []


def test_0の線と選んだ割引率の点を描く() -> None:
    (ax,) = plot_npv_profile(1_000, 300, 0.10).axes
    assert np.asarray(ax.lines[1].get_ydata()).tolist() == [0, 0]
    point = ax.lines[2]
    assert np.asarray(point.get_xdata()).tolist() == [0.10]
    assert np.asarray(point.get_ydata()).tolist() == pytest.approx(
        [net_present_value(0.10, [-1_000] + [300] * 5)]
    )
    assert ax.get_xlim() == (0, 0.30)
