import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter18.plot import plot_efficient_frontier, plot_security_market_line


def _xy(ax: plt.Axes, label: str) -> tuple[list[float], list[float]]:
    (line,) = [x for x in ax.lines if x.get_label() == label]
    return (
        np.asarray(line.get_xdata()).tolist(),
        np.asarray(line.get_ydata()).tolist(),
    )


def test_効率的フロンティアと資本市場線と接点を描く() -> None:
    plt.close("all")
    (ax,) = plot_efficient_frontier(0.02).axes
    risks, returns = _xy(ax, "Efficient frontier")
    assert len(risks) == 30
    assert returns[-1] == pytest.approx(0.10)
    # 左端は、2 つの仮の資産の最小分散の点
    assert (risks[0], returns[0]) == pytest.approx((0.008**0.5, 0.052), abs=1e-4)
    tangent_x, tangent_y = _xy(ax, "Tangency portfolio")
    line_x, line_y = _xy(ax, "Capital market line")
    assert line_x[0] == 0
    assert line_y[0] == pytest.approx(0.02)
    # 資本市場線は、接点を通る
    slope = (line_y[-1] - line_y[0]) / line_x[-1]
    assert 0.02 + slope * tangent_x[0] == pytest.approx(tangent_y[0])
    assert line_x[-1] == pytest.approx(0.22)
    assert ax.get_xlim() == (0, 0.22)
    assert plt.get_fignums() == []


def test_証券市場線の上に選んだベータの点を描く() -> None:
    (ax,) = plot_security_market_line(0.01, 0.06, 1.5).axes
    betas, returns = _xy(ax, "Security market line")
    assert (betas[0], betas[-1]) == (0, 2)
    assert returns == pytest.approx([0.01, 0.11])
    assert _xy(ax, "Market (beta 1)") == ([1], [pytest.approx(0.06)])
    assert _xy(ax, "Selected asset") == ([1.5], [pytest.approx(0.085)])
    assert ax.get_xlim() == (0, 2)
