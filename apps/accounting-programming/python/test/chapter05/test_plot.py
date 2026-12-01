import matplotlib.pyplot as plt
import pytest

from lib.chapter05.plot import plot_legal_reserve


@pytest.mark.parametrize(
    ("reserves", "expected"),
    [(0, [100_000, 2_500_000, 100_000]), (2_450_000, [100_000, 50_000, 50_000])],
)
def test_配当の10分の1と不足額と積立額を比べる(
    reserves: int, expected: list[int]
) -> None:
    plt.close("all")
    # 配当の 10 分の 1 の 1 円未満は切り捨てる
    (ax,) = plot_legal_reserve(1_000_005, 10_000_000, reserves).axes
    assert [bar.get_height() for bar in ax.containers[0]] == expected
    assert ax.get_ylim() == (0, max(expected) * 1.15)
    assert plt.get_fignums() == []


def test_すべて0でも描ける() -> None:
    (ax,) = plot_legal_reserve(0, 0, 0).axes
    assert ax.get_ylim() == (0, 1)
