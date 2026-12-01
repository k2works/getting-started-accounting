---
type: Article
title: "第 15 章: 標準原価の差異分析"
description: "標準原価と実際の原価の差を、材料費の価格差異と数量差異、労務費の賃率差異と作業時間差異、製造間接費の予算・能率・操業度の差異に分ける。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 15 章: 標準原価の差異分析

## 15.1 この章の地図

「目標より高くかかった」だけでは、次の行動が分かりません。差を原因ごとに分けると、値段の問題か、使い方の問題かが見えます。新しい Python の道具はありません。

![直接材料費の差異](images/ch15-material-variance.png)

図の読み方です。左から価格差異（Price）、数量差異（Quantity）、合計（Total）の棒です。**上に伸びる赤い棒は不利、下に伸びる青い棒は有利**です。図は、仮の値の例です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 標準原価計算の差異分析（直接材料費、直接労務費、製造間接費） |
| 新しく使う Python | なし（これまでの復習） |
| ファイル | `lib/chapter15/variances.py`、`lib/chapter15/plot.py`、`test/chapter15/` |
| 前提 | [第 14 章](14-groupby-and-cost-accounting.md) の原価の分類 |

| 差異 | コードの名前 |
| :--- | :--- |
| 直接材料費: 価格差異・数量差異 | `material_variances` |
| 直接労務費: 賃率差異・作業時間差異 | `labor_variances` |
| 製造間接費: 予算差異・能率差異・操業度差異 | `overhead_variances` |
| 不利・有利の呼び方 | `variance_label` |

## 15.2 予想する

材料の標準は、1 kg あたり 100 円で、実際の生産量に対して 1,000 kg でした。実際は、1 kg 110 円で、950 kg を使いました。

1. 価格が上がったことによる差は、いくらですか（実際の数量で計算します）
2. 使う量を減らしたことによる差は、いくらですか（標準の単価で計算します）
3. 合計すると、目標より高くかかったでしょうか、安く済んだでしょうか

## 15.3 差異分析の考え方

**標準原価**は、「このくらいの原価で作るべきだ」という目標の原価です。実際の原価との差を、**原価差異**といいます。この章では、**差異 = 実際 − 標準** とし、**プラスは不利差異、マイナスは有利差異**と呼びます。この符号の約束は、原価の差異のためのものです。利益の差では、向きが反対になります。

### 直接材料費と直接労務費

材料費は「単価 × 数量」、労務費は「賃率 × 時間」です。どちらも、次の形で 2 つに分けます。

| 差異 | 式 |
| :--- | :--- |
| 価格差異（賃率差異） |（実際の単価 − 標準の単価）× **実際の**数量 |
| 数量差異（作業時間差異） |（実際の数量 − 標準の数量）× **標準の**単価 |

価格と数量の両方がずれた部分（（単価の差）×（数量の差））は、この分け方では**価格差異の側**に入ります。標準の数量は、**実際の生産量に対する**標準の数量です。

### 製造間接費

製造間接費は、操業度（作業時間など）を基準に、あらかじめ決めた率で製品に配ります。この章では、固定費の予算と、操業度 1 時間あたりの変動費で予算を決める方法（公式法変動予算と呼ばれます）で、次の 3 つに分けます。

| 差異 | 式 | 何を表すか |
| :--- | :--- | :--- |
| 予算差異 | 実際の発生額 −（変動費率 × 実際時間 + 固定費予算） | 実際の時間に対して、予算より多く使った分 |
| 能率差異 |（実際時間 − 標準時間）× 標準配賦率（変動 + 固定） | 作業の能率が悪くて、余分にかかった分 |
| 操業度差異 |（基準操業度 − 実際時間）× 固定費率 | 設備を予定どおり使えず、固定費が回収できなかった分 |

3 つの合計は、「実際の発生額 − 標準配賦額（標準時間 × 標準配賦率）」に一致します。

!!! note "分け方は、1 つではありません"
    能率差異に固定費を含めない方法など、製造間接費の差異の分け方には、いくつかの流儀があります。この章は、上の定義を使います。企業会計審議会の「原価計算基準」の原文は、確認していません。

## 15.4 プログラミング

### Red と Green: 直接材料費

`practice/chapter15/` を作り、`test_variances.py` を書きます。単価と数量の組み合わせを変えて、**内訳の合計が、実際と標準の原価の差になる**ことも確かめます。`itertools.product` は、複数の並びの、すべての組み合わせを作ります。

<!-- replay: imports practice/chapter15/test_variances.py -->
```python
import itertools

import pytest

from practice.chapter15.variances import material_variances
```

<!-- replay: add practice/chapter15/test_variances.py -->
```python
def test_材料費の差異は価格と数量に分ける() -> None:
    assert material_variances(
        standard_price=100,
        standard_quantity=1_000,
        actual_price=110,
        actual_quantity=950,
    ) == {"price": 9_500, "quantity": -5_000, "total": 4_500}


@pytest.mark.parametrize(
    ("actual_price", "actual_quantity"),
    list(itertools.product([90, 110], [900, 1_200])),
)
def test_材料費の差異の合計は実際と標準の原価の差(
    actual_price: int, actual_quantity: int
) -> None:
    result = material_variances(100, 1_000, actual_price, actual_quantity)
    assert result["total"] == actual_price * actual_quantity - 100 * 1_000
    assert result["price"] + result["quantity"] == result["total"]
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter15.variances'
```

労務費も同じ形なので、2 つの部分を求める関数を、先に分けておきます。

<!-- replay: add practice/chapter15/variances.py -->
```python
def _price_quantity(
    standard_price: int, standard_quantity: int, actual_price: int, actual_quantity: int
) -> tuple[int, int]:
    """価格の差の分と、数量の差の分。両方の差が重なる部分は、価格の側に含める。"""
    price_part = (actual_price - standard_price) * actual_quantity
    quantity_part = (actual_quantity - standard_quantity) * standard_price
    return price_part, quantity_part


def material_variances(
    standard_price: int, standard_quantity: int, actual_price: int, actual_quantity: int
) -> dict[str, int]:
    """直接材料費の価格差異と数量差異。standard_quantity は実際の生産量に対する量。"""
    price, quantity = _price_quantity(
        standard_price, standard_quantity, actual_price, actual_quantity
    )
    return {"price": price, "quantity": quantity, "total": price + quantity}
```

<!-- replay: run -->
```text
5 passed
```

### 直接労務費

<!-- replay: imports practice/chapter15/test_variances.py -->
```python
import itertools

import pytest

from practice.chapter15.variances import labor_variances, material_variances
```

<!-- replay: add practice/chapter15/test_variances.py -->
```python
def test_労務費の差異は賃率と作業時間に分ける() -> None:
    assert labor_variances(
        standard_rate=1_500, standard_hours=200, actual_rate=1_450, actual_hours=230
    ) == {"rate": -11_500, "efficiency": 45_000, "total": 33_500}
```

<!-- replay: add practice/chapter15/variances.py -->
```python
def labor_variances(
    standard_rate: int, standard_hours: int, actual_rate: int, actual_hours: int
) -> dict[str, int]:
    """直接労務費の賃率差異と作業時間差異。"""
    rate, efficiency = _price_quantity(
        standard_rate, standard_hours, actual_rate, actual_hours
    )
    return {"rate": rate, "efficiency": efficiency, "total": rate + efficiency}
```

<!-- replay: run -->
```text
6 passed
```

### 製造間接費

<!-- replay: imports practice/chapter15/test_variances.py -->
```python
import itertools

import pytest

from practice.chapter15.variances import (
    labor_variances,
    material_variances,
    overhead_variances,
)
```

<!-- replay: add practice/chapter15/test_variances.py -->
```python
# 変動費率 200 円、固定費予算 300,000 円、基準操業度 1,000 時間（固定費率 300 円）
OVERHEAD = {"variable_rate": 200, "fixed_budget": 300_000, "normal_hours": 1_000}


def test_製造間接費の差異は予算と能率と操業度に分ける() -> None:
    result = overhead_variances(
        actual_overhead=495_000, actual_hours=900, standard_hours=850, **OVERHEAD
    )
    assert result == {
        "budget": 15_000,
        "efficiency": 25_000,
        "capacity": 30_000,
        "total": 70_000,
    }
    assert all(type(value) is int for value in result.values())


@pytest.mark.parametrize(
    ("actual_hours", "standard_hours"), [(900, 950), (1_100, 1_000), (1_000, 1_000)]
)
def test_製造間接費の差異の合計は実際と標準配賦額の差(
    actual_hours: int, standard_hours: int
) -> None:
    result = overhead_variances(
        actual_overhead=500_000,
        actual_hours=actual_hours,
        standard_hours=standard_hours,
        **OVERHEAD,
    )
    assert result["total"] == 500_000 - standard_hours * 500
    parts = result["budget"] + result["efficiency"] + result["capacity"]
    assert parts == result["total"]


@pytest.mark.parametrize(("fixed", "hours"), [(300_000, 0), (300_001, 1_000)])
def test_固定費率が整数にならない設定は受け付けない(fixed: int, hours: int) -> None:
    with pytest.raises(ValueError, match="基準操業度"):
        overhead_variances(0, 200, fixed, hours, 0, 0)


def test_基準操業度が1時間でも計算できる() -> None:
    assert overhead_variances(15, 2, 3, 1, 1, 1)["total"] == 10
```

合計は、内訳を足さずに、**別の式（実際 − 標準配賦額）で求めます**。内訳の式のどれかが間違っていれば、テストで一致しなくなります。

<!-- replay: add practice/chapter15/variances.py -->
```python
def overhead_variances(
    actual_overhead: int,
    variable_rate: int,
    fixed_budget: int,
    normal_hours: int,
    actual_hours: int,
    standard_hours: int,
) -> dict[str, int]:
    """製造間接費の予算差異・能率差異・操業度差異。

    能率差異に、変動費と固定費の両方を含める方法とする。
    """
    if normal_hours <= 0 or fixed_budget % normal_hours != 0:
        raise ValueError("固定費予算は、基準操業度（1 以上）で割り切れる額にする")
    fixed_rate = fixed_budget // normal_hours
    standard_rate = variable_rate + fixed_rate
    budget = actual_overhead - (variable_rate * actual_hours + fixed_budget)
    efficiency = (actual_hours - standard_hours) * standard_rate
    capacity = (normal_hours - actual_hours) * fixed_rate
    return {
        "budget": budget,
        "efficiency": efficiency,
        "capacity": capacity,
        "total": actual_overhead - standard_hours * standard_rate,
    }
```

固定費率（固定費予算 ÷ 基準操業度）が整数にならない設定は、この章では受け付けません。端数の扱いを決めると、内訳と合計がずれるためです。

<!-- replay: run -->
```text
13 passed
```

### 不利と有利

<!-- replay: imports practice/chapter15/test_variances.py -->
```python
import itertools

import pytest

from practice.chapter15.variances import (
    labor_variances,
    material_variances,
    overhead_variances,
    variance_label,
)
```

<!-- replay: add practice/chapter15/test_variances.py -->
```python
@pytest.mark.parametrize(
    ("amount", "label"), [(1, "不利差異"), (-1, "有利差異"), (0, "差異なし")]
)
def test_プラスは不利でマイナスは有利(amount: int, label: str) -> None:
    assert variance_label(amount) == label
```

<!-- replay: add practice/chapter15/variances.py -->
```python
def variance_label(amount: int) -> str:
    """原価の差異の呼び方を返す。"""
    if amount > 0:
        return "不利差異"
    if amount < 0:
        return "有利差異"
    return "差異なし"
```

<!-- replay: run -->
```text
16 passed
```

### Refactor

材料費と労務費の共通の形は、`_price_quantity` の 1 か所にまとまっています。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter15
```

```text
19 passed
```

### 予想の答え合わせ

`practice/chapter15/answer.py` に保存して、`uv run python -m practice.chapter15.answer` で実行します。

```python
from lib.chapter15.variances import material_variances, variance_label

result = material_variances(100, 1_000, 110, 950)
for name, value in result.items():
    print(name, value, variance_label(value))
```

```text
price 9500 不利差異
quantity -5000 有利差異
total 4500 不利差異
```

- 1 つ目の問い: 9,500 円の不利差異です
- 2 つ目の問い: 5,000 円の有利差異です
- 3 つ目の問い: 合計は 4,500 円の不利で、目標より**高く**かかりました。使う量は減らせましたが、値上がりの影響の方が大きかったからです

### ノートブックで試す

`notebooks/ch15_standard_cost_variances.ipynb` を開き、実際の単価と数量をスライダーで動かします。赤と青の切り替わりを確かめます。

## 15.5 規則で言うと

1. **差異の符号の約束を、最初に決める**
2. **価格差異は実際の数量で、数量差異は標準の単価で計算する**
3. **内訳の合計を、別の式と突き合わせる**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 原価の差異と利益の差 | 原価はプラスが不利、利益はプラスが有利です |
| 能率差異と操業度差異 | 能率は作業のしかた、操業度は設備をどれだけ使えたかです |
| 標準の数量 | 計画の生産量ではなく、実際の生産量に対する標準の数量です |

**このモデルが成り立たない場面**: 差異が出た理由までは分かりません。たとえば、価格差異の原因が、市場の値上がりか、仕入れ方かは、別に調べる必要があります。また、複数の材料の配合が変わる場合の差異は扱っていません。

## 15.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 直接材料費の 2 つの差異の式を書いてください |
| 生成 | 差異の辞書から、不利差異の名前だけを返す関数 `unfavorable` を、テストから書いてください（`total` は除きます） |
| 多様 | 標準の賃率 2,000 円・標準時間 100 時間、実際の賃率 2,100 円・実際時間 90 時間の 2 つの差異を、手で計算してから確かめてください |
| 交互 | 第 14 章の復習です。標準の材料が 1 個あたり 2 kg で、500 個を作りました。標準の数量は何 kg で、実際に 1,100 kg を使い単価が標準どおり 100 円のとき、数量差異はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 15.3 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def unfavorable(result: dict[str, int]) -> list[str]:
        return [k for k, v in result.items() if v > 0 and k != "total"]


    def test_不利な内訳の名前を返す() -> None:
        assert unfavorable({"price": 5, "quantity": -1, "total": 4}) == ["price"]
    ```

    **多様**: 賃率差異は（2,100 − 2,000）× 90 = 9,000（不利）、作業時間差異は（90 − 100）× 2,000 = −20,000（有利）です。

    ```python
    def test_多様の解答() -> None:
        result = labor_variances(2_000, 100, 2_100, 90)
        assert (result["rate"], result["efficiency"]) == (9_000, -20_000)
    ```

    **交互**: 標準の数量は 1,000 kg で、数量差異は（1,100 − 1,000）× 100 = 10,000 円の不利です。

    ```python
    def test_交互の解答() -> None:
        assert material_variances(100, 500 * 2, 100, 1_100)["quantity"] == 10_000
    ```

## 15.7 振り返り

- 価格差異が有利でも、会社にとって良くない場合を 1 つ考えてください
- 「内訳の合計を別の式と突き合わせる」テストで、どんな間違いが見つかりますか

## 15.8 まとめ

- 材料費、労務費、製造間接費の差異を、定義を決めて分けた
- 内訳の合計が、実際と標準の差になることを、テストで確かめた

[第 16 章](16-tax-and-deferred-tax.md) では、税金の計算と税効果会計を学びます。
