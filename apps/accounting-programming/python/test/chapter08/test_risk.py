import pytest

from lib.chapter08.risk import (
    correlation,
    covariance,
    expected_value,
    portfolio_expected_return,
    portfolio_std_dev,
    probability_std_dev,
    probability_variance,
    simulate_returns,
)

# 好況・普通・不況の確率と、2 つの株式の収益率
PROBABILITIES = [0.25, 0.5, 0.25]
STOCK_A = [0.30, 0.10, -0.10]
STOCK_B = [0.00, 0.08, 0.04]


def test_期待値は値と確率の積の合計() -> None:
    assert expected_value(STOCK_A, PROBABILITIES) == pytest.approx(0.10)
    assert expected_value(STOCK_B, PROBABILITIES) == pytest.approx(0.05)
    # 確率 0 の値があってもよい
    assert expected_value([1.0, 2.0], [1.0, 0.0]) == pytest.approx(1.0)


@pytest.mark.parametrize(
    "probabilities", [[0.5, 0.4], [0.5, 0.6], [1.5, -0.5], [], [0.999, 0.0]]
)
def test_確率の合計が1でないか負の確率があれば受け付けない(
    probabilities: list[float],
) -> None:
    with pytest.raises(ValueError, match="確率"):
        expected_value([1.0] * len(probabilities), probabilities)


def test_小数の誤差で合計が1からわずかにずれても受け付ける() -> None:
    probabilities = [0.5, 0.5 + 1e-12]
    assert sum(probabilities) != 1.0
    assert expected_value([1.0, 1.0], probabilities) == pytest.approx(1.0)


def test_値と確率の数が違えば受け付けない() -> None:
    with pytest.raises(ValueError, match="数"):
        expected_value([1.0, 2.0], [1.0])


def test_分散は偏差の2乗の期待値で標準偏差はその平方根() -> None:
    assert probability_variance(STOCK_A, PROBABILITIES) == pytest.approx(0.02)
    assert probability_std_dev(STOCK_A, PROBABILITIES) == pytest.approx(0.02**0.5)


def test_いつも同じ値なら分散は0() -> None:
    assert probability_variance([0.05, 0.05], [0.5, 0.5]) == pytest.approx(0.0)


def test_共分散は偏差の積の期待値() -> None:
    assert covariance(STOCK_A, STOCK_B, PROBABILITIES) == pytest.approx(-0.002)


def test_相関係数は共分散を2つの標準偏差で割る() -> None:
    expected = -0.002 / (0.02**0.5 * 0.0011**0.5)
    assert correlation(STOCK_A, STOCK_B, PROBABILITIES) == pytest.approx(expected)


def test_同じ動きの相関係数は1で逆の動きはマイナス1() -> None:
    opposite = [-value for value in STOCK_A]
    assert correlation(STOCK_A, STOCK_A, PROBABILITIES) == pytest.approx(1.0)
    assert correlation(STOCK_A, opposite, PROBABILITIES) == pytest.approx(-1.0)


def test_値が動かないと相関係数は計算できない() -> None:
    with pytest.raises(ValueError, match="標準偏差"):
        correlation(STOCK_A, [0.05, 0.05, 0.05], PROBABILITIES)


@pytest.mark.parametrize(
    ("weight", "expected"), [(0.0, 0.04), (1.0, 0.10), (0.25, 0.055)]
)
def test_ポートフォリオの期待収益率は組入比率の加重平均(
    weight: float, expected: float
) -> None:
    assert portfolio_expected_return(weight, 0.10, 0.04) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("corr", "expected"),
    [(1.0, 0.15), (0.0, (0.5**2 * 0.04 + 0.5**2 * 0.01) ** 0.5), (-1.0, 0.05)],
)
def test_相関係数が小さいほどポートフォリオのリスクは小さい(
    corr: float, expected: float
) -> None:
    assert portfolio_std_dev(0.5, 0.20, 0.10, corr) == pytest.approx(expected)


@pytest.mark.parametrize(("weight", "expected"), [(0.0, 0.10), (1.0, 0.20)])
def test_片方だけ持てばその資産のリスクになる(weight: float, expected: float) -> None:
    assert portfolio_std_dev(weight, 0.20, 0.10, 0.3) == pytest.approx(expected)


def test_相関係数がマイナス1ならリスクを0にできる組入比率がある() -> None:
    assert portfolio_std_dev(0.25, 0.30, 0.10, -1.0) == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize(
    ("weight", "std_a", "std_b", "corr"),
    [
        (-0.01, 0.2, 0.1, 0.0),
        (1.01, 0.2, 0.1, 0.0),
        (0.5, -0.1, 0.1, 0.0),
        (0.5, 0.1, -0.1, 0.0),
        (0.5, 0.2, 0.1, 1.01),
        (0.5, 0.2, 0.1, -1.01),
    ],
)
def test_ポートフォリオのおかしな入力は受け付けない(
    weight: float, std_a: float, std_b: float, corr: float
) -> None:
    with pytest.raises(ValueError):
        portfolio_std_dev(weight, std_a, std_b, corr)


def test_標準偏差が0の資産は受け付ける() -> None:
    assert portfolio_std_dev(0.5, 0.0, 0.1, 0.0) == pytest.approx(0.05)
    assert portfolio_std_dev(0.5, 0.1, 0.0, 0.0) == pytest.approx(0.05)


def test_同じ種を使えば乱数の結果は同じになる() -> None:
    first = simulate_returns(STOCK_A, PROBABILITIES, trials=20, seed=1)
    assert first == simulate_returns(STOCK_A, PROBABILITIES, trials=20, seed=1)
    assert first != simulate_returns(STOCK_A, PROBABILITIES, trials=20, seed=2)
    assert len(first) == 20
    assert set(first) <= set(STOCK_A)


def test_試行を増やすと平均は期待値に近づく() -> None:
    results = simulate_returns(STOCK_A, PROBABILITIES, trials=100_000, seed=1)
    assert sum(results) / len(results) == pytest.approx(0.10, abs=0.003)


def test_試行の回数が0なら結果は空() -> None:
    assert simulate_returns(STOCK_A, PROBABILITIES, trials=0, seed=1) == []
