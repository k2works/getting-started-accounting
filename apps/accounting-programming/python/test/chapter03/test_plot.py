import matplotlib.pyplot as plt

from lib.chapter03.plot import plot_trial_balance


def test_借方と貸方の残高を科目ごとに積み上げる() -> None:
    plt.close("all")
    (ax,) = plot_trial_balance(300_000, 450_000).axes
    bars = {
        str(c.get_label()): (
            next(iter(c)).get_x() + next(iter(c)).get_width() / 2,
            next(iter(c)).get_y(),
            next(iter(c)).get_height(),
        )
        for c in ax.containers
    }
    assert bars == {
        "Cash": (0, 0, 500_000),
        "Purchases": (0, 500_000, 300_000),
        "Receivables": (0, 800_000, 450_000),
        "Capital": (1, 0, 500_000),
        "Payables": (1, 500_000, 300_000),
        "Sales": (1, 800_000, 450_000),
    }
    assert ax.get_ylim() == (0, 1_250_000 * 1.35)
    assert plt.get_fignums() == []


def test_目盛りは借方と貸方の2列で1円の残高も借方に積む() -> None:
    (ax,) = plot_trial_balance(1, 1).axes
    assert list(ax.get_xticks()) == [0, 1]
    assert [t.get_text() for t in ax.get_xticklabels()] == [
        "Debit balances",
        "Credit balances",
    ]
    sides = {str(c.get_label()): next(iter(c)).get_x() for c in ax.containers}
    assert sides["Purchases"] == sides["Cash"]
    assert sides["Payables"] == sides["Capital"]
    assert sides["Purchases"] != sides["Payables"]
