import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter10.plot import plot_internal_rates


def _roots(investment: int, first: int, second: int) -> list[float]:
    (ax,) = plot_internal_rates(investment, first, second).axes
    return [float(rate) for rate in np.asarray(ax.lines[2].get_xdata())]


def test_曲線と0の線と内部収益率の点を描く() -> None:
    plt.close("all")
    (ax,) = plot_internal_rates(1_000, 2_300, -1_320).axes
    rates = np.asarray(ax.lines[0].get_xdata())
    assert (rates[0], rates[-1]) == pytest.approx((0.0, 0.5))
    assert len(rates) == 101
    assert np.asarray(ax.lines[0].get_ydata())[0] == pytest.approx(-20)
    assert np.asarray(ax.lines[1].get_ydata()).tolist() == [0, 0]
    assert np.asarray(ax.lines[2].get_xdata()).tolist() == pytest.approx([0.1, 0.2])
    assert np.asarray(ax.lines[2].get_ydata()).tolist() == [0, 0]
    assert ax.get_xlim() == (0, 0.5)
    assert ax.get_title() == "NPV and IRR (2 found)"
    assert plt.get_fignums() == []


def test_内部収益率がなければ点を描かない() -> None:
    assert _roots(1_000, 3_000, -2_500) == []


def test_図の範囲の外の内部収益率は点にしない() -> None:
    # 内部収益率は -10% と 100%
    assert _roots(1_000, 900, 0) == []
    assert _roots(1_000, 2_000, 0) == []
    assert _roots(1_000, 1_500, 0) == pytest.approx([0.5])
    assert _roots(1_000, 1_000, 0) == pytest.approx([0.0])
