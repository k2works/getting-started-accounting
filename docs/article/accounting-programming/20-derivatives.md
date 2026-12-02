---
type: Article
title: "第 20 章: デリバティブ"
description: "為替予約と、コールとプットのオプションの満期の損益を NumPy の where で計算し、為替の変動への備え方を比べる。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 20 章: デリバティブ

## 20.1 この章の地図

将来の値段が変わる心配に、どう備えるでしょうか。**将来の値段を今約束する**方法と、**約束する権利だけを買う**方法を、損益の形で比べます。連載の最後の章です。

![オプションの損益](images/ch20-option-profit.png)

図の読み方です。横軸が満期の価格、縦軸が 1 単位当たりの損益です。実線がコールの買い手、破線がプットの買い手、点線がコールの売り手です。縦の灰色の線が行使価格です。図は、仮の値の例です。

記号の意味は、[この記事の読み方](how-to-read.md#symbols) で確認できます。

| 項目 | 内容 |
| :--- | :--- |
| ファイナンスの題材 | 為替予約、コールとプット、本質的価値と時間的価値、輸入と輸出の備え、先物・スワップ |
| 新しく使う Python | `numpy.where`（条件による値の選択） |
| ファイル | `lib/chapter20/derivatives.py`、`lib/chapter20/plot.py`、`test/chapter20/` |
| 前提 | [第 9 章](09-numpy-and-present-value.md) の NumPy |

| 言葉 | コードの名前 |
| :--- | :--- |
| 為替予約の支払額と損益 | `forward_payment`、`forward_gain` |
| コール・プットの満期の価値 | `call_payoff`、`put_payoff` |
| オプションの損益 | `option_profit` |
| 輸入・輸出の備え | `importer_cost_with_call`、`exporter_receipt_with_put` |

## 20.2 予想する

3 か月後に 10,000 ドルを支払う輸入の会社が、1 ドル 150 円で為替予約をしました。

1. 3 か月後の相場が 1 ドル 160 円になったとき、支払う円はいくらですか
2. 行使価格 150、オプション料 3 のコールを買いました。満期の価格が 160 のときと、140 のときの、買い手の 1 単位当たりの損益は、いくらですか
3. コールの**売り手**の損失は、最大でいくらですか

## 20.3 デリバティブの考え方

**デリバティブ**（派生商品）は、為替や株価など、ほかのものの値段をもとにした取引です。

### 為替予約

**為替予約**は、将来の外貨の受け渡しの相場を、今決める約束です。支払う円が今決まるので、相場の変動の影響を受けなくなります。その代わり、相場が有利に動いても、その得はなくなります。**必ず実行する義務**があります。

### オプション

**オプション**は、決めた値段（**行使価格**）で売買する**権利**です。買い手は、**オプション料（プレミアム）**を払い、不利なら権利を使わない（放棄する）ことができます。

| 種類 | 権利 | 買い手が得をするとき |
| :--- | :--- | :--- |
| コール | 買う権利 | 価格が上がる |
| プット | 売る権利 | 価格が下がる |

| 立場 | 損失の最大 | 利益の最大 |
| :--- | :--- | :--- |
| コール・プットの買い手 | オプション料 | コールは上限なし、プットは行使価格 − オプション料 |
| コールの売り手 | **上限なし** | オプション料 |
| プットの売り手 | 行使価格 − オプション料（価格が 0 のとき） | オプション料 |

- 権利を使える時期が満期の日だけのものを**ヨーロピアン**、満期の日まではいつでも使えるものを**アメリカン**と呼びます。この章の損益は、満期の日の値です
- **本質的価値**は、今すぐ権利を使った場合の価値で、マイナスになりません。オプション料から本質的価値を引いた部分が**時間的価値**です。理論上、ヨーロピアンのプットなどでは、時間的価値がマイナスになる場合もあります
- 外貨を**支払う側（輸入）**はコールを、**受け取る側（輸出）**はプットを買うと、不利な変動を限定しながら、有利な変動の得を残せます

### そのほかの取引

| 取引 | 内容 |
| :--- | :--- |
| 先渡取引 | 相手と個別に条件を決めて、将来の売買を約束する（為替予約は、この形の 1 つ） |
| 先物取引 | 取引所で、条件が標準化された将来の売買を約束する |
| スワップ取引 | 金利や通貨などの支払いを、相手と交換する |

!!! warning "学習用の簡略な計算です"
    手数料、時間の価値（金利）、取引の相手が支払えなくなる危険などは考えていません。取引の判断を示すものではありません。

この章の式と用語は、一般的な理論を学習用に簡単にしたものです。オプションの売り手の損失の範囲と、本質的価値・時間的価値の定義は、外部の一次情報とは照合していません。

## 20.4 プログラミング

### Red と Green: 為替予約

金額は整数にします。`practice/chapter20/` を作り、`test_derivatives.py` を書きます。

<!-- replay: imports practice/chapter20/test_derivatives.py -->
```python
from practice.chapter20.derivatives import forward_gain, forward_payment
```

<!-- replay: add practice/chapter20/test_derivatives.py -->
```python
def test_為替予約をすると将来の円の支払額は今決まる() -> None:
    assert forward_payment(10_000, forward_rate=150) == 1_500_000


def test_予約の損益は満期の相場との差() -> None:
    # 輸入する側は、円安（相場が上がる）なら予約が得になる
    assert forward_gain(10_000, 150, spot_at_maturity=160) == 100_000
    assert forward_gain(10_000, 150, spot_at_maturity=140) == -100_000
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter20.derivatives'
```

<!-- replay: add practice/chapter20/derivatives.py -->
```python
def forward_payment(foreign_amount: int, forward_rate: int) -> int:
    """為替予約をした外貨の、満期の円の支払額（または受取額）。"""
    return foreign_amount * forward_rate


def forward_gain(foreign_amount: int, forward_rate: int, spot_at_maturity: int) -> int:
    """外貨を予約の相場で買う側の、予約しない場合と比べた得（マイナスは損）。"""
    return foreign_amount * (spot_at_maturity - forward_rate)
```

<!-- replay: run -->
```text
2 passed
```

### numpy.where で、条件ごとの値を作る

```text
>>> import numpy as np
>>> spots = np.array([140, 160])
>>> np.where(spots > 150, spots - 150, 0)
array([ 0, 10])
```

`np.where(条件, 真のときの値, 偽のときの値)` は、配列の要素ごとに、条件に合う方を選びます。`if` を使った繰り返しを書かずに、すべての価格の結果が一度に得られます。

<!-- replay: imports practice/chapter20/test_derivatives.py -->
```python
import numpy as np

from practice.chapter20.derivatives import (
    call_payoff,
    forward_gain,
    forward_payment,
    put_payoff,
)
```

<!-- replay: add practice/chapter20/test_derivatives.py -->
```python
SPOTS = np.array([130, 150, 170])


def test_コールの価値は行使価格を超えた分() -> None:
    assert call_payoff(SPOTS, strike=150).tolist() == [0, 0, 20]


def test_プットの価値は行使価格を下回った分() -> None:
    assert put_payoff(SPOTS, strike=150).tolist() == [20, 0, 0]


def test_1つの相場でも計算できる() -> None:
    assert float(call_payoff(160, 150)) == 10
    assert float(put_payoff(160, 150)) == 0
```

<!-- replay: imports practice/chapter20/derivatives.py -->
```python
from typing import Any

import numpy as np
from numpy.typing import NDArray

Prices = int | float | NDArray[Any]
```

<!-- replay: add practice/chapter20/derivatives.py -->
```python
def call_payoff(spot: Prices, strike: int) -> NDArray[Any]:
    """満期のコール（買う権利）の価値。行使価格を超えた分。"""
    spots = np.asarray(spot)
    value: NDArray[Any] = np.where(spots > strike, spots - strike, 0)
    return value


def put_payoff(spot: Prices, strike: int) -> NDArray[Any]:
    """満期のプット（売る権利）の価値。行使価格を下回った分。"""
    spots = np.asarray(spot)
    value: NDArray[Any] = np.where(spots < strike, strike - spots, 0)
    return value
```

`Prices` は、「1 つの価格でも、価格の配列でもよい」という型の名前です。`np.asarray` は、どちらも配列にします。

<!-- replay: run -->
```text
5 passed
```

### オプションの損益と、性質のテスト

値を 1 つずつ確かめるだけでなく、**どんな価格でも成り立つはずの性質**を、たくさんの価格で確かめます。買い手と売り手の損益の合計は 0、買い手の損失はオプション料まで、です。

<!-- replay: imports practice/chapter20/test_derivatives.py -->
```python
import numpy as np
import pytest

from practice.chapter20.derivatives import (
    call_payoff,
    forward_gain,
    forward_payment,
    option_profit,
    put_payoff,
)
```

<!-- replay: add practice/chapter20/test_derivatives.py -->
```python
@pytest.mark.parametrize(
    ("kind", "side", "expected"),
    [
        ("call", "buy", [-3, -3, 17]),
        ("call", "sell", [3, 3, -17]),
        ("put", "buy", [17, -3, -3]),
        ("put", "sell", [-17, 3, 3]),
    ],
)
def test_オプションの損益は受け取る価値とプレミアムで決まる(
    kind: str, side: str, expected: list[int]
) -> None:
    assert option_profit(kind, side, SPOTS, 150, 3).tolist() == expected


@pytest.mark.parametrize("kind", ["call", "put"])
def test_買い手と売り手の損益の合計は0(kind: str) -> None:
    spots = np.arange(0, 401, 10)
    total = option_profit(kind, "buy", spots, 150, 7) + option_profit(
        kind, "sell", spots, 150, 7
    )
    assert (total == 0).all()


@pytest.mark.parametrize("kind", ["call", "put"])
def test_買い手の損失はプレミアムまで(kind: str) -> None:
    spots = np.arange(0, 1_001)
    assert option_profit(kind, "buy", spots, 150, 7).min() == -7


def test_コールの売り手の損失は相場が上がるほど大きくなる() -> None:
    losses = option_profit("call", "sell", np.array([1_000, 10_000]), 150, 7)
    assert losses.tolist() == [-843, -9_843]


def test_プットの売り手の損失は行使価格からプレミアムを引いた額まで() -> None:
    assert option_profit("put", "sell", np.arange(0, 1_001), 150, 7).min() == -143


@pytest.mark.parametrize(("kind", "side"), [("swap", "buy"), ("call", "hold")])
def test_知らない種類と立場は受け付けない(kind: str, side: str) -> None:
    with pytest.raises(ValueError, match="種類"):
        option_profit(kind, side, SPOTS, 150, 3)
```

<!-- replay: add practice/chapter20/derivatives.py -->
```python
def option_profit(
    kind: str, side: str, spot: Prices, strike: int, premium: int
) -> NDArray[Any]:
    """満期の損益。kind は "call" か "put"、side は "buy" か "sell"。"""
    if kind not in ("call", "put") or side not in ("buy", "sell"):
        raise ValueError(f"知らない種類か立場: {kind}, {side}")
    payoff = call_payoff if kind == "call" else put_payoff
    buyer = payoff(spot, strike) - premium
    return buyer if side == "buy" else -buyer
```

`call_payoff if kind == "call" else put_payoff` は、使う**関数そのもの**を選びます。

<!-- replay: run -->
```text
17 passed
```

### 輸入と輸出の備え

<!-- replay: imports practice/chapter20/test_derivatives.py -->
```python
import numpy as np
import pytest

from practice.chapter20.derivatives import (
    call_payoff,
    exporter_receipt_with_put,
    forward_gain,
    forward_payment,
    importer_cost_with_call,
    option_profit,
    put_payoff,
    time_value,
)
```

<!-- replay: add practice/chapter20/test_derivatives.py -->
```python
def test_時間的価値はオプション料から本質的価値を引く() -> None:
    assert time_value(premium=12, intrinsic_value=10) == 2


def test_輸入する側はコールで支払いの上限を決める() -> None:
    cost = importer_cost_with_call(10_000, SPOTS, strike=150, premium=3)
    assert cost.tolist() == [1_330_000, 1_530_000, 1_530_000]


def test_輸出する側はプットで受け取りの下限を決める() -> None:
    receipt = exporter_receipt_with_put(10_000, SPOTS, strike=150, premium=3)
    assert receipt.tolist() == [1_470_000, 1_470_000, 1_670_000]
```

<!-- replay: add practice/chapter20/derivatives.py -->
```python
def time_value(premium: int, intrinsic_value: int) -> int:
    """時間的価値 = オプション料 − 本質的価値。"""
    return premium - intrinsic_value


def importer_cost_with_call(
    foreign_amount: int, spot: Prices, strike: int, premium: int
) -> NDArray[Any]:
    """外貨を支払う側が、コールを買った場合の、円の支払額（オプション料を含む）。"""
    profit = option_profit("call", "buy", spot, strike, premium)
    cost: NDArray[Any] = foreign_amount * (np.asarray(spot) - profit)
    return cost


def exporter_receipt_with_put(
    foreign_amount: int, spot: Prices, strike: int, premium: int
) -> NDArray[Any]:
    """外貨を受け取る側が、プットを買った場合の、円の受取額（オプション料を引く）。"""
    profit = option_profit("put", "buy", spot, strike, premium)
    receipt: NDArray[Any] = foreign_amount * (np.asarray(spot) + profit)
    return receipt
```

<!-- replay: run -->
```text
20 passed
```

### Refactor

売り手の損益は、買い手の符号を反対にするだけなので、式は 1 つです。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter20
```

```text
21 passed
```

### 予想の答え合わせ

`practice/chapter20/answer.py` に保存して、`uv run python -m practice.chapter20.answer` で実行します。

```python
import numpy as np

from lib.chapter20.derivatives import forward_payment, option_profit

print(f"{forward_payment(10_000, 150):,}")
print(option_profit("call", "buy", np.array([160, 140]), 150, 3))
print(option_profit("call", "sell", np.array([300, 3_000]), 150, 3))
```

```text
1,500,000
[ 7 -3]
[ -147 -2847]
```

- 1 つ目の問い: 相場が 160 円になっても、1,500,000 円です。予約しなければ 1,600,000 円でした
- 2 つ目の問い: 160 のときは 7 の利益、140 のときは −3（オプション料の損）です
- 3 つ目の問い: **上限はありません**。価格が上がるほど、損失は大きくなります

### ノートブックで試す

`notebooks/ch20_options_and_forwards.ipynb` を開き、行使価格とオプション料をスライダーで動かします。線が折れる位置と高さの変化を確かめます。

## 20.5 規則で言うと

1. **義務の約束と、権利の売買を区別する**
2. **売り手と買い手の損益の合計は 0**（この章の簡略な世界では）
3. **性質のテストは、多くの値で確かめる**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 為替予約とオプション | 予約は実行する義務があり、オプションは使わないことを選べます |
| 本質的価値とオプション料 | オプション料には、時間的価値も含まれます |
| コールの売りとプットの買い | どちらも価格が下がる場面で有利ですが、損失の限られ方が違います |

**このモデルが成り立たない場面**: 満期の前のオプションの値段は、この章の式では計算できません（価格の理論モデルは扱いません）。また、取引の相手が約束を守れない危険、証拠金、手数料を考えていません。

## 20.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | コールとプットの買い手と売り手の、最大の損失を書いてください |
| 生成 | 買い手の損益が 0 になる満期の価格（損益分岐の価格）を返す関数 `breakeven_price` を、テストから書いてください |
| 多様 | 行使価格 150、オプション料 5 のプットを買い、満期の価格が 120 のときの損益を、手で計算してから確かめてください |
| 交互 | 第 7 章の復習です。輸出する会社が、受け取る外貨をプットで備える場合と、何もしない場合で、受取額が同じになる相場はありますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 20.3 の表と見比べます。

    **生成**: コールは行使価格 + オプション料、プットは行使価格 − オプション料です。

    ```python
    def breakeven_price(kind: str, strike: int, premium: int) -> int:
        return strike + premium if kind == "call" else strike - premium


    def test_損益分岐の価格では買い手の損益が0() -> None:
        for kind in ("call", "put"):
            price = breakeven_price(kind, 150, 3)
            assert int(option_profit(kind, "buy", price, 150, 3)) == 0
    ```

    **多様**: （150 − 120）− 5 = 25 の利益です。

    ```python
    def test_多様の解答() -> None:
        assert int(option_profit("put", "buy", 120, 150, 5)) == 25
    ```

    **交互**: プットの損益が 0 になる相場（行使価格 150、オプション料 3 なら 147）で、受取額が同じになります。

    ```python
    def test_交互の解答() -> None:
        receipt = exporter_receipt_with_put(10_000, 147, 150, 3)
        assert int(receipt) == 10_000 * 147
    ```

### 到達チェック

連載の締めくくりです。ノートを閉じて、白紙に書き出してください。

1. 会計（第 1〜7、11〜17 章）とファイナンス（第 8〜10、18〜20 章）で学んだ分野を、できるだけ多く
2. 正味現在価値の式（[第 9 章](09-numpy-and-present-value.md)）
3. CAPM の式（[第 18 章](18-portfolio-and-capm.md)）
4. WACC の式と、配当割引モデルの式（[第 19 章](19-cost-of-capital-and-valuation.md)）
5. コールとプットの違いと、買い手の損失の限度（この章）

??? note "解答（到達チェック）"

    1. 財務諸表、簿記、税務と結合の会計、キャッシュ・フロー計算書、原価計算、経営分析、投資の評価、資本市場、資本コスト、企業価値と株価の評価、デリバティブ
    2. NPV = Σ CFₜ ÷ (1 + r)ᵗ（0 年目の投資を含む）
    3. 期待収益率 = 無リスク利子率 + β ×（市場の期待収益率 − 無リスク利子率）
    4. WACC = E ÷ (E + D) × 株主資本コスト + D ÷ (E + D) × 利子率 ×（1 − 税率）。株価 = 次の期の配当 ÷（株主資本コスト − 成長率）
    5. コールは買う権利、プットは売る権利。買い手の損失は、オプション料まで

## 20.7 振り返り

- この連載で、テストが間違いを見つけてくれた場面を 1 つ思い出してください
- 身の回りの数字で、関数にしてみたい式は何ですか

## 20.8 まとめ

- 為替予約とオプションの満期の損益を、`numpy.where` でまとめて計算した
- どんな価格でも成り立つ性質を、テストにした

これで、全 20 章は終わりです。会計の式を関数にし、テストで確かめ、値を動かして、式の意味と前提を調べてきました。式が成り立たない場面を考える習慣は、どの分野でも役に立ちます。
