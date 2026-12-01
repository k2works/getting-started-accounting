import matplotlib.pyplot as plt

from lib.chapter02.plot import plot_profits


def test_売上高から経常利益までを順に棒で描く() -> None:
    plt.close("all")
    (ax,) = plot_profits(5_000_000, 3_000_000, 1_200_000, 100_000).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Sales",
        "Gross",
        "Operating",
        "Ordinary",
    ]
    heights = [bar.get_height() for bar in ax.containers[0]]
    assert heights == [5_000_000, 2_000_000, 800_000, 700_000]
    assert plt.get_fignums() == []


def test_損失は0より下に伸びる() -> None:
    (ax,) = plot_profits(1_000_000, 900_000, 300_000, 0).axes
    assert [bar.get_height() for bar in ax.containers[0]][-1] == -200_000
    assert ax.get_ylim()[0] < -200_000
