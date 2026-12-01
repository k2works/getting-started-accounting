"""リターン（収益率）とリスク。収益率は小数（0.10 は 10%）。"""

import math
import random


def check_probabilities(values: list[float], probabilities: list[float]) -> None:
    """値と確率の数が同じで、確率が 0 以上、合計が 1 であることを確かめる。"""
    if len(values) != len(probabilities):
        raise ValueError("値と確率の数が違う")
    if any(p < 0 for p in probabilities) or not math.isclose(
        sum(probabilities), 1.0, abs_tol=1e-9
    ):
        raise ValueError("確率は 0 以上で、合計を 1 にする")


def expected_value(values: list[float], probabilities: list[float]) -> float:
    """期待値 = Σ（値 × 確率）。"""
    check_probabilities(values, probabilities)
    return sum(v * p for v, p in zip(values, probabilities, strict=True))


def covariance(xs: list[float], ys: list[float], probabilities: list[float]) -> float:
    """共分散 = Σ（X の偏差 × Y の偏差 × 確率）。"""
    mean_x = expected_value(xs, probabilities)
    mean_y = expected_value(ys, probabilities)
    products = [(x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True)]
    return expected_value(products, probabilities)


def probability_variance(values: list[float], probabilities: list[float]) -> float:
    """確率で重みづけた分散 = Σ（偏差の 2 乗 × 確率）。自分自身との共分散。"""
    return covariance(values, values, probabilities)


def probability_std_dev(values: list[float], probabilities: list[float]) -> float:
    """標準偏差 = 分散の平方根。"""
    return math.sqrt(probability_variance(values, probabilities))


def correlation(xs: list[float], ys: list[float], probabilities: list[float]) -> float:
    """相関係数 = 共分散 ÷（X の標準偏差 × Y の標準偏差）。"""
    scale = probability_std_dev(xs, probabilities) * probability_std_dev(
        ys, probabilities
    )
    if math.isclose(scale, 0.0, abs_tol=1e-12):
        raise ValueError("標準偏差が 0 の値は、相関係数を計算できない")
    return covariance(xs, ys, probabilities) / scale


def portfolio_expected_return(
    weight_a: float, return_a: float, return_b: float
) -> float:
    """2 資産のポートフォリオの期待収益率 = 組入比率での加重平均。"""
    return weight_a * return_a + (1 - weight_a) * return_b


def portfolio_std_dev(
    weight_a: float, std_a: float, std_b: float, corr: float
) -> float:
    """2 資産のポートフォリオの標準偏差。組入比率は 0 から 1（空売りはしない）。"""
    if not 0 <= weight_a <= 1:
        raise ValueError("組入比率は 0 以上 1 以下にする")
    if std_a < 0 or std_b < 0:
        raise ValueError("標準偏差は 0 以上にする")
    if not -1 <= corr <= 1:
        raise ValueError("相関係数は -1 以上 1 以下にする")
    part_a, part_b = weight_a * std_a, (1 - weight_a) * std_b
    variance = part_a**2 + part_b**2 + 2 * corr * part_a * part_b
    # 理論上 0 の分散が、小数の誤差でわずかに負になることがある
    return math.sqrt(max(variance, 0.0))


def simulate_returns(
    values: list[float], probabilities: list[float], trials: int, seed: int
) -> list[float]:
    """確率に従って収益率を trials 回選ぶ。同じ seed なら、同じ結果になる。"""
    check_probabilities(values, probabilities)
    generator = random.Random(seed)
    return generator.choices(values, weights=probabilities, k=trials)
