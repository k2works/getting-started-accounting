"""ポートフォリオと CAPM。収益率は小数（0.10 は 10%）。空売りはしないと仮定する。"""

from collections.abc import Callable, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

from lib.chapter08.risk import covariance, probability_variance

_TOLERANCE = 1e-9


def covariance_matrix(
    stds: Sequence[float], correlations: Sequence[Sequence[float]]
) -> NDArray[np.float64]:
    """標準偏差の並びと相関係数の行列から、共分散行列を作る。"""
    corr = np.asarray(correlations, dtype=np.float64)
    deviations = np.asarray(stds, dtype=np.float64)
    if (
        corr.shape != (len(deviations), len(deviations))
        or not np.allclose(corr, corr.T)
        or not np.allclose(np.diag(corr), 1)
        or bool((np.abs(corr) > 1).any())
    ):
        raise ValueError("相関係数は、対角が 1 で左右対称の行列にする")
    matrix: NDArray[np.float64] = corr * np.outer(deviations, deviations)
    return matrix


def weighted_return(weights: Sequence[float], returns: Sequence[float]) -> float:
    """組入比率で重みづけた期待収益率。"""
    return float(np.dot(weights, returns))


def portfolio_volatility(
    weights: Sequence[float] | NDArray[np.float64], matrix: NDArray[np.float64]
) -> float:
    """ポートフォリオの標準偏差 = √(w' Σ w)。"""
    w = np.asarray(weights, dtype=np.float64)
    variance = float(w @ matrix @ w)
    return float(np.sqrt(max(variance, 0.0)))


def _optimize(
    objective: Callable[[NDArray[np.float64]], float],
    size: int,
    constraints: list[dict[str, object]],
) -> NDArray[np.float64]:
    """組入比率が 0 以上で合計 1 の条件で、objective が最小の比率を求める。"""
    total = {"type": "eq", "fun": lambda w: np.sum(w) - 1}
    result = minimize(
        objective,
        np.full(size, 1 / size),
        method="SLSQP",
        bounds=[(0.0, 1.0)] * size,
        constraints=[total, *constraints],
        options={"ftol": 1e-12, "maxiter": 500},
    )
    if not result.success:
        raise RuntimeError(f"組入比率が求まらない: {result.message}")
    weights = np.clip(result.x, 0.0, 1.0)
    optimal: NDArray[np.float64] = weights / weights.sum()
    return optimal


def min_variance_weights(
    returns: Sequence[float],
    matrix: NDArray[np.float64],
    target_return: float | None = None,
) -> NDArray[np.float64]:
    """分散が最小の組入比率。target_return を指定すると、その期待収益率の中で最小。"""
    constraints: list[dict[str, object]] = []
    if target_return is not None:
        low, high = min(returns), max(returns)
        if not low - _TOLERANCE <= target_return <= high + _TOLERANCE:
            raise ValueError("目標の期待収益率は、資産の最小と最大の間にする")
        constraints.append(
            {"type": "eq", "fun": lambda w: np.dot(w, returns) - target_return}
        )
    return _optimize(lambda w: float(w @ matrix @ w), len(returns), constraints)


def efficient_frontier(
    returns: Sequence[float], matrix: NDArray[np.float64], points: int
) -> list[tuple[float, float]]:
    """最小分散の点から最大の期待収益率までの、(リスク, 期待収益率) の並び。"""
    lowest = weighted_return(list(min_variance_weights(returns, matrix)), returns)
    frontier = []
    for target in np.linspace(lowest, max(returns), points):
        weights = min_variance_weights(returns, matrix, float(target))
        frontier.append((portfolio_volatility(weights, matrix), float(target)))
    return frontier


def sharpe_ratio(expected: float, std: float, risk_free: float) -> float:
    """シャープレシオ =（期待収益率 − 無リスク利子率）÷ 標準偏差。"""
    if std <= 0:
        raise ValueError("標準偏差は 0 より大きくする")
    return (expected - risk_free) / std


def tangency_weights(
    returns: Sequence[float], matrix: NDArray[np.float64], risk_free: float
) -> NDArray[np.float64]:
    """シャープレシオが最大の組入比率（接点ポートフォリオ）。"""
    if max(returns) <= risk_free:
        raise ValueError("無リスク利子率を超える期待収益率の資産がない")

    def negative_sharpe(w: NDArray[np.float64]) -> float:
        std = portfolio_volatility(w, matrix)
        return -sharpe_ratio(float(np.dot(w, returns)), std, risk_free)

    return _optimize(negative_sharpe, len(returns), [])


def capital_market_line(
    risk: float, risk_free: float, market_return: float, market_std: float
) -> float:
    """資本市場線。無リスク資産と市場ポートフォリオを組み合わせた期待収益率。"""
    return risk_free + sharpe_ratio(market_return, market_std, risk_free) * risk


def asset_beta(
    asset: list[float], market: list[float], probabilities: list[float]
) -> float:
    """β = 資産と市場の共分散 ÷ 市場の分散。"""
    variance = probability_variance(market, probabilities)
    if variance <= 1e-12:
        raise ValueError("市場の収益率が動かないと、β は計算できない")
    return covariance(asset, market, probabilities) / variance


def capm_return(risk_free: float, beta: float, market_return: float) -> float:
    """CAPM の期待収益率 = 無リスク利子率 + β × 市場リスクプレミアム。"""
    return risk_free + beta * (market_return - risk_free)


def portfolio_beta(weights: Sequence[float], betas: Sequence[float]) -> float:
    """ポートフォリオの β は、組入比率の加重平均。"""
    return weighted_return(weights, betas)
