from types import SimpleNamespace

import numpy as np
import pytest

from lib.chapter08.risk import portfolio_std_dev
from lib.chapter18.portfolio import (
    asset_beta,
    capital_market_line,
    capm_return,
    covariance_matrix,
    efficient_frontier,
    min_variance_weights,
    portfolio_beta,
    portfolio_volatility,
    sharpe_ratio,
    tangency_weights,
    weighted_return,
)

# 2 つの資産（期待収益率、標準偏差）と、相関係数
RETURNS = [0.10, 0.04]
STDS = [0.20, 0.10]
UNCORRELATED = covariance_matrix(STDS, [[1, 0], [0, 1]])


def test_共分散行列は標準偏差と相関係数から作る() -> None:
    matrix = covariance_matrix(STDS, [[1, 0.5], [0.5, 1]])
    assert matrix == pytest.approx(np.array([[0.04, 0.01], [0.01, 0.01]]))


@pytest.mark.parametrize(
    "correlations",
    [[[1]], [[1, 0.5], [0.4, 1]], [[0.9, 0], [0, 1]], [[1, 1.1], [1.1, 1]]],
)
def test_相関係数の行列がおかしければ受け付けない(
    correlations: list[list[float]],
) -> None:
    with pytest.raises(ValueError, match="相関"):
        covariance_matrix(STDS, correlations)


def test_期待収益率は組入比率の加重平均() -> None:
    assert weighted_return([0.5, 0.5], RETURNS) == pytest.approx(0.07)


@pytest.mark.parametrize("corr", [-1.0, 0.0, 0.5, 1.0])
def test_行列で求めたリスクは2資産の式と一致する(corr: float) -> None:
    matrix = covariance_matrix(STDS, [[1, corr], [corr, 1]])
    assert portfolio_volatility([0.25, 0.75], matrix) == pytest.approx(
        portfolio_std_dev(0.25, 0.20, 0.10, corr)
    )


def test_最小分散の組入比率は式で求めた値と一致する() -> None:
    # 相関 0 の 2 資産では、資産 A の比率は 0.01 ÷ (0.04 + 0.01)
    weights = min_variance_weights(RETURNS, UNCORRELATED)
    assert weights == pytest.approx([0.2, 0.8], abs=1e-5)


def test_目標の期待収益率を指定すると組入比率が決まる() -> None:
    weights = min_variance_weights(RETURNS, UNCORRELATED, target_return=0.07)
    assert weights == pytest.approx([0.5, 0.5], abs=1e-5)
    # 最小と最大の期待収益率は、ちょうどでも指定できる
    for target, expected in [(0.04, [0.0, 1.0]), (0.10, [1.0, 0.0])]:
        weights = min_variance_weights(RETURNS, UNCORRELATED, target_return=target)
        assert weights == pytest.approx(expected, abs=1e-5)


def test_空売りをしないので組入比率は0以上で合計は1() -> None:
    matrix = covariance_matrix(STDS, [[1, 0.9], [0.9, 1]])
    weights = min_variance_weights(RETURNS, matrix)
    assert weights == pytest.approx([0.0, 1.0], abs=1e-5)
    assert weights.min() >= 0
    assert weights.sum() == pytest.approx(1.0)


@pytest.mark.parametrize("target", [0.03, 0.11])
def test_届かない目標の期待収益率は受け付けない(target: float) -> None:
    with pytest.raises(ValueError, match="目標"):
        min_variance_weights(RETURNS, UNCORRELATED, target_return=target)


def test_最適化が失敗したら黙って値を返さずエラーにする(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # 関数が使う minimize を、必ず失敗するものに差し替える
    failed = SimpleNamespace(success=False, message="打ち切り", x=np.array([0.5, 0.5]))
    monkeypatch.setitem(
        min_variance_weights.__globals__, "minimize", lambda *a, **k: failed
    )
    with pytest.raises(RuntimeError, match="打ち切り"):
        min_variance_weights(RETURNS, UNCORRELATED)


def test_効率的フロンティアは最小分散から最大の期待収益率まで() -> None:
    points = efficient_frontier(RETURNS, UNCORRELATED, points=5)
    assert len(points) == 5
    risks = [risk for risk, _ in points]
    returns = [value for _, value in points]
    assert returns[0] == pytest.approx(0.2 * 0.10 + 0.8 * 0.04, abs=1e-5)
    assert returns[-1] == pytest.approx(0.10)
    assert risks == sorted(risks)
    assert risks[-1] == pytest.approx(0.20, abs=1e-5)


def test_シャープレシオは超過収益をリスクで割る() -> None:
    assert sharpe_ratio(0.10, 0.20, risk_free=0.02) == pytest.approx(0.4)


@pytest.mark.parametrize("std", [0.0, -0.1])
def test_リスクが0以下ならシャープレシオは計算できない(std: float) -> None:
    with pytest.raises(ValueError, match="標準偏差"):
        sharpe_ratio(0.1, std, 0.0)


def test_接点ポートフォリオはシャープレシオが最大() -> None:
    # 相関 0 では、比率は (超過収益 ÷ 分散) に比例する。
    # 答えが探し始めの値（半分ずつ）と同じになる利子率では、確かめにならない
    weights = tangency_weights(RETURNS, UNCORRELATED, risk_free=0.0)
    scores = [0.10 / 0.04, 0.04 / 0.01]
    assert weights == pytest.approx([s / sum(scores) for s in scores], abs=1e-4)
    # 超過収益がマイナスの資産は持たない
    weights = tangency_weights(RETURNS, UNCORRELATED, risk_free=0.05)
    assert weights == pytest.approx([1.0, 0.0], abs=1e-4)


def test_無リスク利子率を超える資産がなければ接点はない() -> None:
    with pytest.raises(ValueError, match="無リスク"):
        tangency_weights(RETURNS, UNCORRELATED, risk_free=0.10)


def test_資本市場線はリスクに比例して期待収益率が増える() -> None:
    assert capital_market_line(0.0, 0.02, 0.08, 0.15) == pytest.approx(0.02)
    assert capital_market_line(0.15, 0.02, 0.08, 0.15) == pytest.approx(0.08)
    assert capital_market_line(0.30, 0.02, 0.08, 0.15) == pytest.approx(0.14)


PROBABILITIES = [0.25, 0.5, 0.25]
MARKET = [0.20, 0.08, -0.04]


def test_ベータは市場との共分散を市場の分散で割る() -> None:
    doubled = [2 * r for r in MARKET]
    assert asset_beta(doubled, MARKET, PROBABILITIES) == pytest.approx(2.0)
    assert asset_beta(MARKET, MARKET, PROBABILITIES) == pytest.approx(1.0)
    assert asset_beta([0.03] * 3, MARKET, PROBABILITIES) == pytest.approx(0.0)


def test_市場が動かなければベータは計算できない() -> None:
    with pytest.raises(ValueError, match="市場"):
        asset_beta(MARKET, [0.05] * 3, PROBABILITIES)


def test_CAPMは無リスク利子率にベータ倍の市場リスクプレミアムを足す() -> None:
    assert capm_return(0.01, 1.5, 0.06) == pytest.approx(0.085)
    assert capm_return(0.01, 0.0, 0.06) == pytest.approx(0.01)
    assert capm_return(0.01, 1.0, 0.06) == pytest.approx(0.06)


def test_ポートフォリオのベータは加重平均() -> None:
    assert portfolio_beta([0.5, 0.5], [0.0, 1.0]) == pytest.approx(0.5)
