---
type: Article
title: "第 8 章: 乱数と、投資のリターンとリスク"
description: "確率で重みづけた期待値・分散・相関係数を関数にし、乱数のシミュレーションと 2 資産のポートフォリオでリスクの低減を確かめる。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 8 章: 乱数と、投資のリターンとリスク

## 8.1 この章の地図

将来の収益は、1 つの値に決まりません。起こりうる値と確率で、**平均的な収益**と**ばらつき**を表します。そして、2 つの資産を組み合わせると、ばらつきがどう変わるかを調べます。

![2 資産のポートフォリオ](images/ch08-portfolio.png)

図の読み方です。横軸がリスク（標準偏差）、縦軸が期待収益率です。四角が資産 A、三角が資産 B です。曲線は、2 つの組入比率を変えたときの点の集まりで、黒い丸は、ある比率の**ポートフォリオ**（資産の組み合わせ）です。

記号の意味は、[この記事の読み方](how-to-read.md#symbols) で確認できます。

| 項目 | 内容 |
| :--- | :--- |
| ファイナンスの題材 | 期待収益率、分散と標準偏差、共分散と相関係数、2 資産のポートフォリオ |
| 新しく使う Python | `random`（乱数と種）、`zip` |
| ファイル | `lib/chapter08/risk.py`、`lib/chapter08/plot.py`、`test/chapter08/` |
| 前提 | [第 7 章](07-plotting-and-break-even.md)。共分散は、NumPy を使わずに書きます |

| 式 | コードの名前 |
| :--- | :--- |
| 期待値 = Σ（値 × 確率） | `expected_value` |
| 分散 = Σ（偏差² × 確率）、標準偏差 = √分散 | `probability_variance`、`probability_std_dev` |
| 共分散 = Σ（X の偏差 × Y の偏差 × 確率） | `covariance` |
| 相関係数 = 共分散 ÷（σx × σy） | `correlation` |
| ポートフォリオの期待収益率とリスク | `portfolio_expected_return`、`portfolio_std_dev` |

収益率は、小数で表します（0.10 は 10%）。σ（シグマ）は標準偏差の記号です。

## 8.2 予想する

景気が、好況・普通・不況になる確率が、それぞれ 25%・50%・25% です。株式 A の収益率は、順に 30%・10%・−10% です。

1. 株式 A の期待収益率は、何 % ですか
2. 標準偏差が、どちらも 10% の 2 つの資産を、半分ずつ持ちます。相関係数が 0 のとき、ポートフォリオの標準偏差は 10% より大きいでしょうか、小さいでしょうか
3. 同じ 2 つの資産で、相関係数が +1 のとき、標準偏差はいくつになりますか

## 8.3 リターンとリスクの考え方

- **期待収益率**は、起こりうる収益率を、確率で重みづけて平均した値です
- **偏差**は、それぞれの値と期待値の差です。偏差の 2 乗を確率で重みづけて平均した値が**分散**、その平方根が**標準偏差**です
- この章では、**ばらつきの大きさをリスク**と考えます。期待値より高くなる方向のばらつきも含みます
- **共分散**は、2 つの値の偏差の積の平均です。同じ向きに動くとプラス、逆向きに動くとマイナスになります
- **相関係数**は、共分散を 2 つの標準偏差で割った値で、−1 から +1 の範囲です

2 資産のポートフォリオの期待収益率は、組入比率で重みづけた平均です。一方、リスクは、単純な平均にはなりません。資産 A の比率を w とすると、次の式になります（ρ は相関係数）。

$$\sigma_p^2 = w^2\sigma_A^2 + (1-w)^2\sigma_B^2 + 2\rho\, w(1-w)\,\sigma_A\sigma_B$$

最後の項に ρ があるので、相関係数が小さいほど、リスクは小さくなります。これが**分散投資によるリスクの低減**です。

## 8.4 プログラミング

### Red と Green: 期待値

確率の合計が 1 でないデータは、受け付けないことにします。小数の合計は、第 2 章で見た誤差があるので、`==` ではなく `math.isclose`（ほぼ等しい）で調べます。`practice/chapter08/test_risk.py` を書きます。

<!-- replay: imports practice/chapter08/test_risk.py -->
```python
import pytest

from practice.chapter08.risk import expected_value
```

<!-- replay: add practice/chapter08/test_risk.py -->
```python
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
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter08.risk'
```

<!-- replay: add practice/chapter08/risk.py -->
```python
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
```

- `any(条件 for ...)` は、1 つでも条件を満たせば真になります
- `math.isclose(a, b, abs_tol=1e-9)` は、差が 0.000000001 以内なら、等しいとみなします
- `zip(values, probabilities, strict=True)` は、2 つのリストの同じ位置の値を組にします。`strict=True` を付けると、長さが違うときにエラーになります

<!-- replay: run -->
```text
8 passed
```

### 分散、標準偏差、共分散

分散は、**自分自身との共分散**です。式を 2 回書かずに、`covariance` を呼んで作ります。

<!-- replay: imports practice/chapter08/test_risk.py -->
```python
import pytest

from practice.chapter08.risk import (
    covariance,
    expected_value,
    probability_std_dev,
    probability_variance,
)
```

<!-- replay: add practice/chapter08/test_risk.py -->
```python
def test_分散は偏差の2乗の期待値で標準偏差はその平方根() -> None:
    assert probability_variance(STOCK_A, PROBABILITIES) == pytest.approx(0.02)
    assert probability_std_dev(STOCK_A, PROBABILITIES) == pytest.approx(0.02**0.5)


def test_いつも同じ値なら分散は0() -> None:
    assert probability_variance([0.05, 0.05], [0.5, 0.5]) == pytest.approx(0.0)


def test_共分散は偏差の積の期待値() -> None:
    assert covariance(STOCK_A, STOCK_B, PROBABILITIES) == pytest.approx(-0.002)
```

<!-- replay: add practice/chapter08/risk.py -->
```python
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
```

<!-- replay: run -->
```text
11 passed
```

#### 標準ライブラリの分散との違い

Python には、`statistics` というモジュールがあります。ただし、これは確率を受け取らず、並んだデータを同じ重みで扱います。

```text
>>> import statistics
>>> statistics.pvariance([1, 2, 3, 4])
1.25
>>> statistics.variance([1, 2, 3, 4])
1.6666666666666667
```

`pvariance` はデータの数で割り、`variance` は「データの数 − 1」で割ります（データが、全体の一部の**標本**の場合に使います）。この章の分散は、確率が分かっている場合の分散です。**どの分散なのかを、名前で区別します。**

### 相関係数

<!-- replay: imports practice/chapter08/test_risk.py -->
```python
import pytest

from practice.chapter08.risk import (
    correlation,
    covariance,
    expected_value,
    probability_std_dev,
    probability_variance,
)
```

<!-- replay: add practice/chapter08/test_risk.py -->
```python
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
```

<!-- replay: add practice/chapter08/risk.py -->
```python
def correlation(xs: list[float], ys: list[float], probabilities: list[float]) -> float:
    """相関係数 = 共分散 ÷（X の標準偏差 × Y の標準偏差）。"""
    scale = probability_std_dev(xs, probabilities) * probability_std_dev(
        ys, probabilities
    )
    if math.isclose(scale, 0.0, abs_tol=1e-12):
        raise ValueError("標準偏差が 0 の値は、相関係数を計算できない")
    return covariance(xs, ys, probabilities) / scale
```

<!-- replay: run -->
```text
14 passed
```

相関係数が表すのは、**直線的な**関係の強さです。次の例では、y は x の 2 乗で完全に決まりますが、相関係数は 0 です。相関係数が 0 でも、「関係がない」とは言えません。

```text
>>> from lib.chapter08.risk import correlation
>>> correlation([-1, 0, 1], [1, 0, 1], [1/3, 1/3, 1/3])
0.0
```

### 2 資産のポートフォリオ

<!-- replay: imports practice/chapter08/test_risk.py -->
```python
import pytest

from practice.chapter08.risk import (
    correlation,
    covariance,
    expected_value,
    portfolio_expected_return,
    portfolio_std_dev,
    probability_std_dev,
    probability_variance,
)
```

<!-- replay: add practice/chapter08/test_risk.py -->
```python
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
```

<!-- replay: add practice/chapter08/risk.py -->
```python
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
```

この章では、組入比率を 0 から 1 の間にします。持っていない資産を借りて売る**空売り**は扱いません。相関係数が −1 のとき、分散は理論上 0 になる比率がありますが、小数の誤差で、わずかに負になることがあります。そのまま平方根をとるとエラーになるので、`max(variance, 0.0)` で 0 にします。

<!-- replay: run -->
```text
30 passed
```

### 乱数でシミュレーションする

確率に従って、収益率を何回も選んでみます。コンピューターの乱数は、**種**（seed）という出発点の値から、決まった順で作られます。同じ種なら同じ結果になるので、テストができます。

```text
>>> import random
>>> random.Random(1).choices(["表", "裏"], k=5)
['表', '裏', '裏', '表', '表']
>>> random.Random(1).choices(["表", "裏"], k=5)
['表', '裏', '裏', '表', '表']
```

テストでは、結果の値そのものではなく、**性質**を確かめます。同じ種なら同じ、違う種なら違う、回数が合っている、そして回数を増やすと平均が期待値に近づく、の 4 つです。

<!-- replay: imports practice/chapter08/test_risk.py -->
```python
import pytest

from practice.chapter08.risk import (
    correlation,
    covariance,
    expected_value,
    portfolio_expected_return,
    portfolio_std_dev,
    probability_std_dev,
    probability_variance,
    simulate_returns,
)
```

<!-- replay: add practice/chapter08/test_risk.py -->
```python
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
```

<!-- replay: add practice/chapter08/risk.py -->
```python
def simulate_returns(
    values: list[float], probabilities: list[float], trials: int, seed: int
) -> list[float]:
    """確率に従って収益率を trials 回選ぶ。同じ seed なら、同じ結果になる。"""
    check_probabilities(values, probabilities)
    generator = random.Random(seed)
    return generator.choices(values, weights=probabilities, k=trials)
```

<!-- replay: run -->
```text
33 passed
```

平均は、回数を増やすほど、いつも近づくわけではありません。次は、株式 A を種 1 で試した結果です。1,000 回の平均は、10 回の平均より、期待値から離れています。回数が多いほど、大きく外れる**可能性が小さくなる**、という性質です。

```python
from lib.chapter08.risk import simulate_returns

for trials in (10, 100, 1_000, 100_000):
    results = simulate_returns([0.30, 0.10, -0.10], [0.25, 0.5, 0.25], trials, seed=1)
    print(f"{trials:>7,} 回: 平均 {sum(results) / len(results):.4f}")
```

```text
     10 回: 平均 0.1000
    100 回: 平均 0.0940
  1,000 回: 平均 0.0924
100,000 回: 平均 0.1001
```

### Refactor

分散は共分散から、標準偏差は分散から作ったので、偏差の計算は 1 か所にしかありません。図の関数 `plot_portfolio` は、第 7 章と同じ作り方です（`lib/chapter08/plot.py`）。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter08
```

```text
36 passed
```

### 予想の答え合わせ

`practice/chapter08/answer.py` に保存して、`uv run python -m practice.chapter08.answer` で実行します。

```python
from lib.chapter08.risk import expected_value, portfolio_std_dev, probability_std_dev

probabilities = [0.25, 0.5, 0.25]
stock_a = [0.30, 0.10, -0.10]
print(f"期待値 {expected_value(stock_a, probabilities):.2%}")
print(f"標準偏差 {probability_std_dev(stock_a, probabilities):.2%}")
for corr in (1.0, 0.0, -1.0):
    risk = portfolio_std_dev(0.5, 0.10, 0.10, corr)
    print(f"相関係数 {corr:+.1f}: リスク {risk:.2%}")
```

```text
期待値 10.00%
標準偏差 14.14%
相関係数 +1.0: リスク 10.00%
相関係数 +0.0: リスク 7.07%
相関係数 -1.0: リスク 0.00%
```

- 1 つ目の問い: 期待収益率は 10% です
- 2 つ目の問い: 7.07% で、10% より**小さく**なります。同じリスクの資産を 2 つ持っても、動きがそろわなければ、ばらつきは打ち消し合います
- 3 つ目の問い: 10% のままです。同じように動くので、組み合わせても減りません。−1 なら、この例では 0% になります

### ノートブックで試す

`notebooks/ch08_random_and_risk.ipynb` を開き、相関係数と資産 A の組入比率をスライダーで動かします。相関係数を下げると、曲線が左にふくらみます。このノートブックと図では、資産 A（期待収益率 10%、標準偏差 20%）と資産 B（4%、10%）を仮定しています。

## 8.5 規則で言うと

1. **確率のデータは、合計を確かめてから使う**
2. **期待収益率は加重平均、リスクは加重平均とは限らない**
3. **乱数のテストは、種を固定して、性質を確かめる**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 分散と標準偏差 | 標準偏差は分散の平方根で、収益率と同じ単位です |
| 確率の分散と標本の分散 | 確率が分かる場合と、観測したデータから推定する場合で、式が違います |
| 相関係数 0 と無関係 | 0 は直線的な関係がないという意味で、独立とは限りません |

**このモデルが成り立たない場面**: 確率と収益率が分かっていると仮定しています。実際は、過去のデータから推定するしかなく、推定は変わります。また、相関係数は、市場が大きく下がる局面で変化することがあります。標準偏差は、大きな損失の起こりやすさを、十分に表せないことがあります。

## 8.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 期待値、分散、共分散の式を紙に書いてください |
| 生成 | 標準偏差を期待値で割った値（**変動係数**）を返す関数 `coefficient_of_variation` を、テストから書いてください。期待値が 0 以下なら `ValueError` にします |
| 多様 | 確率 50%・50% で、収益率が 20%・0% の資産の、期待収益率と標準偏差を、手で計算してから確かめてください |
| 交互 | 第 7 章の復習です。固定費 900,000 円、変動費率 70% の会社の売上高が、確率 50%・50% で 4,000,000 円か 2,000,000 円になります。利益の期待値はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 8.1 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def coefficient_of_variation(
        values: list[float], probabilities: list[float]
    ) -> float:
        mean = expected_value(values, probabilities)
        if mean <= 0:
            raise ValueError("期待値は 0 より大きくなければならない")
        return probability_std_dev(values, probabilities) / mean


    def test_変動係数は標準偏差を期待値で割る() -> None:
        result = coefficient_of_variation([0.3, 0.1, -0.1], [0.25, 0.5, 0.25])
        assert result == pytest.approx(0.02**0.5 / 0.1)
        with pytest.raises(ValueError):
            coefficient_of_variation([0.1, -0.1], [0.5, 0.5])
    ```

    **多様**: 期待収益率は 10%、偏差は ±10% なので、標準偏差は 10% です。

    ```python
    def test_多様の解答() -> None:
        assert expected_value([0.2, 0.0], [0.5, 0.5]) == pytest.approx(0.1)
        assert probability_std_dev([0.2, 0.0], [0.5, 0.5]) == pytest.approx(0.1)
    ```

    **交互**: 利益は 300,000 円か −300,000 円なので、期待値は 0 円です。売上高の期待値 3,000,000 円が、ちょうど損益分岐点だからです。

    ```python
    def test_交互の解答() -> None:
        profits = [cvp_profit(sales, 70, 900_000) for sales in (4_000_000, 2_000_000)]
        assert profits == [300_000, -300_000]
        assert expected_value(profits, [0.5, 0.5]) == 0
    ```

## 8.7 振り返り

- 相関係数が小さい資産を組み合わせると、なぜリスクが下がるのか、式のどの項を使って説明しますか
- 乱数を使うプログラムをテストするとき、何を固定し、何を確かめますか

## 8.8 まとめ

- 期待値・分散・相関係数を、確率で重みづけて関数にした
- 2 資産を組み合わせると、相関係数が +1 より小さければ、リスクは加重平均より小さくなる
- 乱数は、種を固定して再現し、性質をテストした

第 3 部の [第 9 章](09-numpy-and-present-value.md) では、NumPy を使って、お金の時間的な価値を計算します。
