import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter11.cash_flow import load_company
from lib.chapter12.plot import plot_ratio_trend, plot_roe_decomposition
from lib.chapter12.profitability import capital_returns


def test_指定した比率を期ごとの線にする() -> None:
    plt.close("all")
    table = capital_returns(load_company())
    (ax,) = plot_ratio_trend(table).axes
    lines = {str(x.get_label()): np.asarray(x.get_ydata()).tolist() for x in ax.lines}
    assert list(lines) == list(table.index)
    assert lines["return_on_equity"] == pytest.approx(
        table.T["return_on_equity"].tolist()
    )
    assert [t.get_text() for t in ax.get_xticklabels()] == ["FY1", "FY2", "FY3"]
    assert ax.get_ylim()[0] == 0
    assert plt.get_fignums() == []


def test_利益率と回転率とレバレッジからROAとROEを棒で比べる() -> None:
    plt.close("all")
    (ax,) = plot_roe_decomposition(0.05, 1.2, 2.5).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Net margin",
        "Net ROA",
        "ROE",
    ]
    assert [bar.get_height() for bar in ax.containers[0]] == pytest.approx(
        [0.05, 0.06, 0.15]
    )
    assert ax.get_ylim() == (0, pytest.approx(0.15 * 1.2))
    assert plt.get_fignums() == []


def test_すべて0でも描ける() -> None:
    (ax,) = plot_roe_decomposition(0.0, 0.5, 1.0).axes
    assert ax.get_ylim() == (0, 1)
