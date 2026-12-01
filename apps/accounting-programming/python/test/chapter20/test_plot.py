import matplotlib.pyplot as plt
import numpy as np

from lib.chapter20.plot import plot_option_profit


def test_コールの買い手と売り手とプットの買い手の損益を描く() -> None:
    plt.close("all")
    (ax,) = plot_option_profit(150, 3).axes
    lines = {str(x.get_label()): x for x in ax.lines[:3]}
    assert list(lines) == ["Call buyer", "Put buyer", "Call seller"]
    spots = np.asarray(lines["Call buyer"].get_xdata())
    assert (spots[0], spots[-1]) == (50, 250)
    at = {name: np.asarray(x.get_ydata()) for name, x in lines.items()}
    assert (at["Call buyer"][0], at["Call buyer"][-1]) == (-3, 97)
    assert (at["Put buyer"][0], at["Put buyer"][-1]) == (97, -3)
    assert (at["Call seller"] == -at["Call buyer"]).all()
    assert np.asarray(ax.lines[3].get_ydata()).tolist() == [0, 0]
    assert np.asarray(ax.lines[4].get_xdata()).tolist() == [150, 150]
    assert ax.get_xlim() == (50, 250)
    assert plt.get_fignums() == []
