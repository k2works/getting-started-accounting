---
type: Article
title: "第 18 章: ポートフォリオと CAPM"
description: "NumPy の行列と SciPy の最適化で、効率的フロンティア、接点ポートフォリオ、資本市場線、β、CAPM を計算する。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 18 章: ポートフォリオと CAPM

## 18.1 この章の地図

第 8 章では、2 つの資産の比率を手で変えました。この章では、**リスクが最も小さい組み合わせをコンピューターに探させます**。そして、個々の資産に求められる収益率を表す CAPM を学びます。

![効率的フロンティアと資本市場線](images/ch18-efficient-frontier.png)

図の読み方です。横軸がリスク（標準偏差）、縦軸が期待収益率です。実線が**効率的フロンティア**、破線が**資本市場線**（CML）、黒い丸が**接点ポートフォリオ**です。次の図は、CAPM の**証券市場線**（SML）で、横軸が β、縦軸が期待収益率です。

![証券市場線](images/ch18-security-market-line.png)

記号の意味は、[この記事の読み方](how-to-read.md#symbols) で確認できます。

| 項目 | 内容 |
| :--- | :--- |
| ファイナンスの題材 | 効率的フロンティア、無リスク資産、資本市場線、β、CAPM、証券市場線 |
| 新しく使う Python | NumPy の行列の計算、`scipy.optimize.minimize` |
| ファイル | `lib/chapter18/portfolio.py`、`lib/chapter18/plot.py`、`test/chapter18/` |
| 前提 | [第 8 章](08-random-and-risk.md) の分散と相関、[第 10 章](10-scipy-and-investment-appraisal.md) の SciPy |

| 式 | コードの名前 |
| :--- | :--- |
| ポートフォリオの分散 = w' Σ w | `portfolio_volatility` |
| シャープレシオ =（期待収益率 − 無リスク利子率）÷ 標準偏差 | `sharpe_ratio` |
| β = 市場との共分散 ÷ 市場の分散 | `asset_beta` |
| CAPM: 無リスク利子率 + β ×（市場の期待収益率 − 無リスク利子率） | `capm_return` |

## 18.2 予想する

資産 A は期待収益率 10%・標準偏差 20%、資産 B は 4%・10% で、2 つの相関係数は 0 です。

1. リスクが最も小さくなる組み合わせでは、資産 A の比率は 50% より多いでしょうか、少ないでしょうか
2. 無リスク利子率が 1%、市場の期待収益率が 6% のとき、β が 1.5 の株式の CAPM の期待収益率は何 % ですか
3. 無リスク資産と、市場全体を、半分ずつ持つと、β はいくつですか

## 18.3 ポートフォリオと CAPM の考え方

同じリスクなら期待収益率が高い組み合わせがよく、同じ期待収益率ならリスクが小さい組み合わせがよい、と考えます。**効率的フロンティア**は、そうした組み合わせの集まりで、リスクが最も小さい点（最小分散の点）より上の部分です。

**無リスク資産**（収益率が確実な資産）を加えると、無リスク利子率の点から、効率的フロンティアに接する直線の上の組み合わせが、いちばん有利になります。この直線が**資本市場線**で、接点の組み合わせは、傾き（**シャープレシオ**）が最大になります。理論では、投資家が同じ予想をすると、この接点は**市場ポートフォリオ**（市場全体の組み合わせ）になります。

個々の資産のリスクのうち、分散投資で消せない部分は、市場の動きに対する**感応度 β** で表します。β が 1 なら市場と同じように、1 より大きければ市場より大きく動きます。**CAPM**（資本資産価格モデル）は、期待収益率が β に比例して決まるとする理論です。

$$E(R_i) = R_f + \beta_i \,(E(R_m) - R_f)$$

市場の期待収益率と無リスク利子率の差を、**市場リスクプレミアム**と呼びます。β と期待収益率の関係の直線が、**証券市場線**です。

!!! warning "理論の前提"
    CAPM や効率的フロンティアは、多くの仮定の上の理論です。投資の判断を示すものではありません。この章では、**空売り（持っていない資産を借りて売ること）はしない**と仮定します。

この章の式と用語は、一般的な理論を学習用に簡単にしたものです。効率的フロンティアの範囲（最小分散点より上の部分）と、CAPM の前提は、外部の一次情報とは照合していません。

## 18.4 プログラミング

### NumPy の行列

```text
>>> import numpy as np
>>> np.array([[1, 2], [3, 4]]) @ np.array([1, 1])
array([3, 7])
>>> np.outer([1, 2], [1, 2])
array([[1, 2],
       [2, 4]])
```

- `@` は**行列の積**です。`*` は、同じ位置の要素どうしの掛け算で、違います
- `np.outer(a, b)` は、a の各要素と b の各要素を掛けた表を作ります

資産が何個あっても、**共分散行列** Σ（相関係数の行列に、標準偏差の組み合わせを掛けたもの）を使うと、ポートフォリオの分散は `w @ Σ @ w` の 1 つの式です。

### Red と Green: 共分散行列とリスク

`practice/chapter18/` を作り、`test_portfolio.py` を書きます。第 8 章の 2 資産の式と、**同じ答えになること**を確かめます。

<!-- replay: imports practice/chapter18/test_portfolio.py -->
```python
import numpy as np
import pytest

from lib.chapter08.risk import portfolio_std_dev
from practice.chapter18.portfolio import (
    covariance_matrix,
    portfolio_volatility,
    weighted_return,
)
```

<!-- replay: add practice/chapter18/test_portfolio.py -->
```python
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
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter18.portfolio'
```

<!-- replay: add practice/chapter18/portfolio.py -->
```python
from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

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
```

<!-- replay: run -->
```text
10 passed
```

### minimize で組み合わせを探す

`scipy.optimize.minimize` は、関数の値が最も小さくなる入力を、少しずつ動かして探します。

```text
>>> from scipy.optimize import minimize
>>> result = minimize(lambda x: (x[0] - 2) ** 2, [0.0])
>>> result.success, round(float(result.x[0]), 4)
(True, 2.0)
```

- 最初の引数が、小さくしたい関数、次が、探し始める値です
- 結果の `success` は、**見つかったかどうか**です。見つからなくても、値は返ってきます。**必ず確かめて、失敗ならエラーにします**
- `constraints` で「合計が 1」などの条件を、`bounds` で値の範囲を指定します。`"SLSQP"` は、条件を扱える方法の名前です

失敗した場合にエラーになることは、普通の入力では確かめにくいので、`monkeypatch`（テストの間だけ、部品を差し替える pytest の道具）で、必ず失敗する `minimize` に差し替えて確かめます。

最適化の結果は、小数の誤差を含むので、テストは `abs=1e-5` のように、許す差を指定して比べます。2 資産で相関 0 の場合は、答えが式で分かるので、**式の答えと一致することを確かめます**。

<!-- replay: imports practice/chapter18/test_portfolio.py -->
```python
from types import SimpleNamespace

import numpy as np
import pytest

from lib.chapter08.risk import portfolio_std_dev
from practice.chapter18.portfolio import (
    covariance_matrix,
    min_variance_weights,
    portfolio_volatility,
    weighted_return,
)
```

<!-- replay: add practice/chapter18/test_portfolio.py -->
```python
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
```

<!-- replay: imports practice/chapter18/portfolio.py -->
```python
from collections.abc import Callable, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize
```

<!-- replay: add practice/chapter18/portfolio.py -->
```python
_TOLERANCE = 1e-9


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
```

<!-- replay: run -->
```text
16 passed
```

### 効率的フロンティアと資本市場線

最小分散の点から、期待収益率が最大の資産まで、目標を少しずつ上げて、それぞれ最小のリスクを求めると、効率的フロンティアになります。

<!-- replay: imports practice/chapter18/test_portfolio.py -->
```python
from types import SimpleNamespace

import numpy as np
import pytest

from lib.chapter08.risk import portfolio_std_dev
from practice.chapter18.portfolio import (
    capital_market_line,
    covariance_matrix,
    efficient_frontier,
    min_variance_weights,
    portfolio_volatility,
    sharpe_ratio,
    tangency_weights,
    weighted_return,
)
```

<!-- replay: add practice/chapter18/test_portfolio.py -->
```python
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
```

テストを書くときに、**1 つ落とし穴があります**。`minimize` は、半分ずつの比率から探し始めます。無リスク利子率を 2% にすると、正しい答えもちょうど半分ずつになるので、**探し方が間違っていても、テストが通ってしまいます**。答えが探し始めの値と違う条件で、確かめます。

接点ポートフォリオは、シャープレシオが最大の組み合わせです。`minimize` は最小を探すので、**符号を反対にして**渡します。

<!-- replay: add practice/chapter18/portfolio.py -->
```python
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
```

<!-- replay: run -->
```text
23 passed
```

### β と CAPM

β は、第 8 章の共分散と分散から作ります。

<!-- replay: imports practice/chapter18/test_portfolio.py -->
```python
from types import SimpleNamespace

import numpy as np
import pytest

from lib.chapter08.risk import portfolio_std_dev
from practice.chapter18.portfolio import (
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
```

<!-- replay: add practice/chapter18/test_portfolio.py -->
```python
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
```

<!-- replay: imports practice/chapter18/portfolio.py -->
```python
from collections.abc import Callable, Sequence

import numpy as np
from numpy.typing import NDArray
from scipy.optimize import minimize

from lib.chapter08.risk import covariance, probability_variance
```

<!-- replay: add practice/chapter18/portfolio.py -->
```python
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
```

<!-- replay: run -->
```text
27 passed
```

### Refactor

組み合わせを探す部分は `_optimize` の 1 つにまとめ、最小分散と接点で使いました。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter18
```

```text
29 passed
```

### 予想の答え合わせ

`practice/chapter18/answer.py` に保存して、`uv run python -m practice.chapter18.answer` で実行します。

```python
from lib.chapter18.portfolio import (
    capm_return,
    covariance_matrix,
    min_variance_weights,
    portfolio_beta,
)

matrix = covariance_matrix([0.20, 0.10], [[1, 0], [0, 1]])
print(min_variance_weights([0.10, 0.04], matrix).round(4))
print(f"{capm_return(0.01, 1.5, 0.06):.2%}")
print(portfolio_beta([0.5, 0.5], [0.0, 1.0]))
```

```text
[0.2 0.8]
8.50%
0.5
```

- 1 つ目の問い: 資産 A は 20% で、50% より少なくなります。リスクの大きい資産を、少なく持ちます
- 2 つ目の問い: 8.50% です
- 3 つ目の問い: 0.5 です。無リスク資産の β は 0、市場の β は 1 だからです

### ノートブックで試す

`notebooks/ch18_matrix_and_capm.ipynb` を開き、無リスク利子率・市場の期待収益率・β をスライダーで動かします。効率的フロンティアの図は、スライダーの前のセルに表示されます。

## 18.5 規則で言うと

1. **最適化の結果は、成功したかを確かめる**
2. **式で答えが分かる場合と突き合わせる**
3. **仮定（空売りの有無など）を、コードの条件にする**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 資本市場線と証券市場線 | 資本市場線の横軸は標準偏差、証券市場線の横軸は β です |
| 標準偏差と β | 標準偏差は全体のばらつき、β は市場の動きへの感応度です |
| 最小分散の点と接点 | 最小分散はリスクだけ、接点は無リスク利子率を超える収益とリスクの比で選びます |

**このモデルが成り立たない場面**: 期待収益率・標準偏差・相関係数は、推定するしかありません。推定が少し変わると、最適な比率が大きく変わることがあります。実際の市場では、CAPM が説明できない収益の違いも指摘されています。β も、期間の取り方で変わります。

## 18.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | CAPM の式を、文字の意味とともに書いてください |
| 生成 | CAPM の期待収益率と、予想している収益率の差（超過分）を返す関数 `alpha` を、テストから書いてください |
| 多様 | β が −0.5 の資産の CAPM の期待収益率を、無リスク利子率 2%、市場 8% で手で計算してから確かめてください |
| 交互 | 第 8 章の復習です。相関係数が −1 の場合、18.2 の 2 資産で最小分散の組み合わせのリスクは、いくつになりますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 18.3 の式と見比べます。

    **生成**: 実装の例です。

    ```python
    def alpha(expected: float, risk_free: float, beta: float, market: float) -> float:
        return expected - capm_return(risk_free, beta, market)


    def test_CAPMより高い予想はプラス() -> None:
        assert alpha(0.10, 0.01, 1.5, 0.06) == pytest.approx(0.015)
    ```

    **多様**: 2% − 0.5 × 6% = −1% です。

    ```python
    def test_多様の解答() -> None:
        assert capm_return(0.02, -0.5, 0.08) == pytest.approx(-0.01)
    ```

    **交互**: 0 にできます。

    ```python
    def test_交互の解答() -> None:
        matrix = covariance_matrix([0.20, 0.10], [[1, -1], [-1, 1]])
        weights = min_variance_weights([0.10, 0.04], matrix)
        assert portfolio_volatility(weights, matrix) == pytest.approx(0, abs=1e-4)
    ```

## 18.7 振り返り

- 相関の小さい資産を加えると、効率的フロンティアはどちらに動きますか
- `success` を確かめないと、どんな問題が起きますか

## 18.8 まとめ

- 行列で、何個の資産でもリスクを計算できるようにした
- `minimize` で、最小分散と接点のポートフォリオを求め、式の答えと突き合わせた
- β と CAPM で、資産に求められる収益率を表した

[第 19 章](19-cost-of-capital-and-valuation.md) では、CAPM を使って資本コストを求め、会社と株式の価値を計算します。
