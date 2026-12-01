import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from lib.chapter01.plot import plot_balance_sheet


def _bars(fig: Figure) -> dict[str, tuple[float, float, float]]:
    """凡例の名前 -> (棒の中心の x, 下端, 高さ)。"""
    (ax,) = fig.axes
    found = {}
    for container in ax.containers:
        (bar,) = list(container)
        assert isinstance(bar, Rectangle)
        center = bar.get_x() + bar.get_width() / 2
        found[str(container.get_label())] = (center, bar.get_y(), bar.get_height())
    return found


def test_左に資産を右に負債と純資産を積む() -> None:
    bars = _bars(plot_balance_sheet(1_000_000, 600_000))
    assert bars == {
        "Assets": (0, 0, 1_000_000),
        "Liabilities": (1, 0, 600_000),
        "Net assets": (1, 600_000, 400_000),
    }


def test_債務超過は不足分を左に積んで高さをそろえる() -> None:
    bars = _bars(plot_balance_sheet(500_000, 800_000))
    assert bars == {
        "Assets": (0, 0, 500_000),
        "Deficit": (0, 500_000, 300_000),
        "Liabilities": (1, 0, 800_000),
    }


def test_純資産がちょうど0なら不足分でなく高さ0の純資産を描く() -> None:
    bars = _bars(plot_balance_sheet(500_000, 500_000))
    assert bars["Net assets"] == (1, 500_000, 0)
    assert "Deficit" not in bars


def test_縦軸は0から始まり一番高い列の上に凡例の余白を取る() -> None:
    (ax,) = plot_balance_sheet(500_000, 800_000).axes
    assert ax.get_ylim() == (0, 800_000 * 1.25)


def test_すべて0でも描ける() -> None:
    (ax,) = plot_balance_sheet(0, 0).axes
    assert ax.get_ylim() == (0, 1)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_balance_sheet(1_000_000, 600_000)
    assert plt.get_fignums() == []
