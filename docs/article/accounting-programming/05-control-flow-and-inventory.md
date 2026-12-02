---
type: Article
title: "第 5 章: 制御フローと棚卸資産"
description: "先入先出法・移動平均法・総平均法で期末の在庫を計算し、棚卸減耗費・商品評価損・配当の準備金を扱いながら、条件分岐と繰り返しを学ぶ。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 5 章: 制御フローと棚卸資産

## 5.1 この章の地図

仕入れの値段が変わると、期末に残った商品の金額は、計算の方法で変わります。条件分岐と繰り返しを使って、3 つの方法を比べます。後半では、剰余金の配当で積み立てる準備金を計算します。

![配当と準備金の積立額](images/ch05-legal-reserve.png)

図は、ある会社の「配当の 10 分の 1（Dividend / 10）」「準備金の不足額（Shortfall）」と、実際の積立額（Transfer）です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 棚卸資産の単価、棚卸減耗費、商品評価損、売上原価、配当と準備金 |
| 新しく使う Python | `if`（条件分岐）、`while`（繰り返し） |
| あわせて出てくる | `continue`、`min` と `max`（組み込み関数）。`if` は、第 1 章で名前だけ紹介しました |
| ファイル | `lib/chapter05/inventory.py`、`test/chapter05/` |
| 前提 | [第 4 章](04-functions-and-adjustments.md) |

| 会計の言葉 | コードの名前 |
| :--- | :--- |
| 先入先出法・移動平均法・総平均法 | `fifo_inventory`・`moving_average_inventory`・`periodic_average_inventory` |
| 売上原価 = 仕入の合計 − 期末の在庫 | `cost_of_goods_sold` |
| 棚卸減耗費・商品評価損 | `shrinkage_loss`・`valuation_loss` |
| 準備金の積立額 | `legal_reserve_amount` |

## 5.2 予想する

次の順で、商品を仕入れ（受け入れ）、払い出しました。

| 順 | 取引 | 数量 | 単価（円） |
| ---: | :--- | ---: | ---: |
| 1 | 仕入 | 10 | 100 |
| 2 | 仕入 | 10 | 130 |
| 3 | 払い出し | 15 | — |
| 4 | 仕入 | 5 | 160 |

1. 先入先出法で、期末の在庫（10 個）はいくらですか
2. 先入先出法・移動平均法・総平均法のうち、この例で期末の在庫の金額が一番大きいのはどれだと思いますか
3. 資本金 10,000,000 円の会社で、資本準備金と利益準備金の合計が 2,450,000 円です。1,000,000 円の配当をするとき、準備金に積み立てる額はいくらですか

## 5.3 在庫と準備金の考え方

### 売上原価と期末の在庫

商品の流れは、「期首の在庫 + 仕入 = 売上原価 + 期末の在庫」です。期末の在庫が決まると、売上原価も決まります。同じ商品を違う値段で仕入れたときは、どの値段を使うかの方法を決めます。

| 方法 | 考え方 |
| :--- | :--- |
| 先入先出法 | 先に仕入れた商品から払い出すと考える |
| 移動平均法 | 仕入れのたびに、平均の単価を計算し直す |
| 総平均法 | 期間の仕入れ全体の平均の単価を、まとめて使う |

### 帳簿と実物の差、値下がり

- **棚卸減耗費**: 実地で数えると、帳簿より数が少ないときの損失です。（帳簿の数量 − 実地の数量）× 原価
- **商品評価損**: **正味売却価額**（売価から、売るまでにかかる費用の見込みを引いた額）が原価より下がったときは、貸借対照表の金額を正味売却価額まで下げます（企業会計基準第 9 号「棚卸資産の評価に関する会計基準」の考え方。この記事では解説資料で確認したもので、基準の原文は確認していません）。（原価 − 正味売却価額）× 実地の数量

### 剰余金の配当と準備金

会社法では、剰余金の配当をするとき、減る剰余金の 10 分の 1 を**資本準備金か利益準備金**に積み立てます（第 445 条第 4 項）。ただし、2 つの準備金の合計が**資本金の 4 分の 1** に達していれば、積み立ては要りません。達していないときの額は、「不足額」と「配当の 10 分の 1」の少ない方です（会社計算規則 第 22 条）。どちらの準備金に積むかは、配当の原資で決まります。この章では、合計の積立額だけを計算します。

配当には、ほかにも制限があります。たとえば、純資産額が 3,000,000 円を下回る会社には、剰余金の配当の規定が適用されません（会社法 第 458 条）。

### 株式の発行

株式を発行して払い込まれた額は、原則として資本金にします。ただし、払込額の **2 分の 1 を超えない額**は、資本金にしないことができます。資本金にしなかった額は、**資本準備金にしなければなりません**（会社法 第 445 条第 1〜3 項）。

条文は 2026-12-01 に [e-Gov 法令検索](https://laws.e-gov.go.jp/) で確認しました。

## 5.4 プログラミング

### 条件分岐と繰り返し

```text
>>> stock = 3
>>> if stock == 0:
...     print("なし")
... elif stock < 5:
...     print("少ない")
... else:
...     print("十分")
...
少ない
>>> while stock > 0:
...     stock -= 1
...
>>> stock
0
>>> min(7, 5), max(7, 5)
(5, 7)
```

- `if` / `elif` / `else` は、上から順に条件を調べ、最初に真になった所だけを実行します
- `while 条件:` は、条件が真の間、繰り返します。繰り返しの中で条件が変わらないと、終わらなくなります
- `stock -= 1` は、`stock = stock - 1` と同じです
- 繰り返しの中の `continue` は、残りを飛ばして、次の回に進みます

### Red と Green: 共通の確認と先入先出法

在庫の動きは、`(種類, 数量, 単価)` の組で表します。種類は `"in"`（仕入）か `"out"`（払い出し）です。`practice/chapter05/test_inventory.py` を書きます。

<!-- replay: imports practice/chapter05/test_inventory.py -->
```python
import pytest

from practice.chapter05.inventory import fifo_inventory
```

<!-- replay: add practice/chapter05/test_inventory.py -->
```python
# 10 個 @100 円で仕入れ、10 個 @130 円で仕入れ、15 個を払い出し、5 個 @160 円で仕入れる
MOVES = [
    ("in", 10, 100),
    ("in", 10, 130),
    ("out", 15, 0),
    ("in", 5, 160),
]


def test_先入先出法は先に仕入れた分から払い出す() -> None:
    # 残りは 130 円が 5 個と、160 円が 5 個
    assert fifo_inventory(MOVES) == 1_450
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter05.inventory'
```

先入先出法は、仕入れた順に「残りの数量と単価」を並べて、払い出しのたびに先頭から減らします。種類の間違いと、在庫より多い払い出しを断る確認は、3 つの方法で使うので、`check_move` に分けます。

<!-- replay: add practice/chapter05/inventory.py -->
```python
# 在庫の動き 1 件は、(種類 "in" か "out", 数量, 仕入れの単価)。払い出しの単価は 0
Move = tuple[str, int, int]


def check_move(kind: str, quantity: int, stock: int) -> None:
    """在庫の動きの種類と、払い出しの数量が在庫以下であることを確かめる。"""
    if kind not in ("in", "out"):
        raise ValueError(f"知らない種類の取引: {kind}")
    if kind == "out" and quantity > stock:
        raise ValueError(f"在庫が足りない: 在庫 {stock}、払い出し {quantity}")


def fifo_inventory(moves: list[Move]) -> int:
    """先入先出法の期末の在庫の金額を返す。"""
    lots: list[list[int]] = []  # [残りの数量, 単価] を、仕入れた順に並べる
    for kind, quantity, price in moves:
        check_move(kind, quantity, sum(lot[0] for lot in lots))
        if kind == "in":
            lots.append([quantity, price])
            continue
        while quantity > 0:
            used = min(quantity, lots[0][0])
            lots[0][0] -= used
            quantity -= used
            if lots[0][0] == 0:
                lots.pop(0)
    return sum(count * price for count, price in lots)
```

<!-- replay: run -->
```text
1 passed
```

### 移動平均法と総平均法

3 つの方法に共通の約束（全部払い出すと 0、在庫より多くは払い出せない、など）は、`parametrize` で**関数そのものを値として渡して**、まとめてテストします。

<!-- replay: imports practice/chapter05/test_inventory.py -->
```python
import pytest

from practice.chapter05.inventory import (
    fifo_inventory,
    moving_average_inventory,
    periodic_average_inventory,
)
```

<!-- replay: add practice/chapter05/test_inventory.py -->
```python
def test_移動平均法は仕入れのたびに平均の単価を求め直す() -> None:
    # 払い出しの前の平均は 115 円。残り 5 個で 575 円に、800 円を足す
    assert moving_average_inventory(MOVES) == 1_375


def test_総平均法は期間全体の平均の単価を使う() -> None:
    # 25 個で 3,100 円。残り 10 個は 1,240 円
    assert periodic_average_inventory(MOVES) == 1_240


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_ちょうど全部を払い出すと在庫は0(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("in", 3, 100), ("out", 3, 0)]) == 0


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_払い出しが続いても残りの在庫は正しく減る(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("in", 10, 100), ("out", 5, 0), ("out", 5, 0)]) == 0


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_在庫より多くは払い出せない(method) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(ValueError, match="在庫"):
        method([("in", 3, 100), ("out", 4, 0)])


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_取引がなければ在庫は0(method) -> None:  # type: ignore[no-untyped-def]
    assert method([]) == 0


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_1個の払い出しも在庫に反映する(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("in", 3, 100), ("out", 1, 0)]) == 200


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_数量が0の払い出しは何も変えない(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("out", 0, 0)]) == 0


def test_仕入れが1回だけなら総平均法はその金額のまま() -> None:
    assert periodic_average_inventory([("in", 1, 100)]) == 100


def test_平均法の1円未満の扱いは切り捨てで整数になる() -> None:
    moves = [("in", 1, 100), ("in", 2, 101), ("out", 1, 0)]
    # 3 個で 302 円。移動平均法は払い出す 100 円を引き、総平均法は 201 円
    assert moving_average_inventory(moves) == 202
    assert periodic_average_inventory(moves) == 201
    assert isinstance(moving_average_inventory(moves), int)
    assert isinstance(periodic_average_inventory(moves), int)


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_知らない種類の取引は受け付けない(method) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(ValueError, match="種類"):
        method([("move", 1, 100)])


def test_仕入れより先の払い出しは総平均法でも受け付けない() -> None:
    with pytest.raises(ValueError, match="在庫"):
        periodic_average_inventory([("out", 1, 0), ("in", 3, 100)])
```

`# type: ignore[no-untyped-def]` は、型を検査する道具向けの注記です。テストの実行には影響しません。1 個や 0 個の払い出し、割り切れない金額は、普通の例では見落とすので、専用のテストを置きます。

<!-- replay: add practice/chapter05/inventory.py -->
```python
def moving_average_inventory(moves: list[Move]) -> int:
    """移動平均法の期末の在庫の金額を返す。払い出す金額の 1 円未満は切り捨てる。"""
    stock, value = 0, 0
    for kind, quantity, price in moves:
        check_move(kind, quantity, stock)
        if kind == "in":
            stock += quantity
            value += quantity * price
        elif quantity > 0:
            value -= value * quantity // stock
            stock -= quantity
    return value


def periodic_average_inventory(moves: list[Move]) -> int:
    """総平均法の期末の在庫の金額を返す。1 円未満は切り捨てる。"""
    stock, bought, total = 0, 0, 0
    for kind, quantity, price in moves:
        check_move(kind, quantity, stock)
        if kind == "in":
            stock += quantity
            bought += quantity
            total += quantity * price
        else:
            stock -= quantity
    if bought == 0:
        return 0
    return total * stock // bought
```

移動平均法は、金額と数量の合計を持ち、払い出しのたびに「金額 × 払い出す数量 ÷ 在庫の数量」を引きます。平均の単価を小数で持たないので、誤差が出ません。1 円未満の切り捨ては、学習用の仮定です。

<!-- replay: run -->
```text
27 passed
```

### 売上原価、棚卸減耗費、商品評価損

<!-- replay: imports practice/chapter05/test_inventory.py -->
```python
import pytest

from practice.chapter05.inventory import (
    cost_of_goods_sold,
    fifo_inventory,
    moving_average_inventory,
    periodic_average_inventory,
    shrinkage_loss,
    valuation_loss,
)
```

<!-- replay: add practice/chapter05/test_inventory.py -->
```python
def test_売上原価は仕入れの合計から期末の在庫を引いた額() -> None:
    assert cost_of_goods_sold(MOVES, ending_inventory=1_450) == 1_650


def test_棚卸減耗費は足りない数量に原価を掛ける() -> None:
    assert shrinkage_loss(book_quantity=100, actual_quantity=97, unit_cost=500) == 1_500


def test_数量が帳簿どおりなら棚卸減耗費は0() -> None:
    assert shrinkage_loss(100, 100, 500) == 0


def test_実地の数量が帳簿より多い場合は扱わない() -> None:
    with pytest.raises(ValueError):
        shrinkage_loss(100, 101, 500)


def test_商品評価損は値下がりの額に実地の数量を掛ける() -> None:
    assert valuation_loss(unit_cost=500, net_selling_price=420, quantity=97) == 7_760


def test_値上がりしても評価の益は計上しない() -> None:
    assert valuation_loss(unit_cost=500, net_selling_price=600, quantity=97) == 0
```

<!-- replay: add practice/chapter05/inventory.py -->
```python
def cost_of_goods_sold(moves: list[Move], ending_inventory: int) -> int:
    """売上原価 = 仕入れの合計（期首の在庫を含む） − 期末の在庫。"""
    purchases = sum(qty * price for kind, qty, price in moves if kind == "in")
    return purchases - ending_inventory


def shrinkage_loss(book_quantity: int, actual_quantity: int, unit_cost: int) -> int:
    """棚卸減耗費 = (帳簿の数量 − 実地の数量) × 原価の単価。"""
    if actual_quantity > book_quantity:
        raise ValueError("実地の数量が帳簿より多い場合は扱わない")
    return (book_quantity - actual_quantity) * unit_cost


def valuation_loss(unit_cost: int, net_selling_price: int, quantity: int) -> int:
    """商品評価損 = (原価 − 正味売却価額) × 実地の数量。値上がりは 0。"""
    return max(unit_cost - net_selling_price, 0) * quantity
```

<!-- replay: run -->
```text
33 passed
```

### 配当の準備金

不足額は、マイナスにならないように `max(..., 0)` にします。積立額は、2 つの値の小さい方なので `min` です。

<!-- replay: imports practice/chapter05/test_inventory.py -->
```python
import pytest

from practice.chapter05.inventory import (
    cost_of_goods_sold,
    fifo_inventory,
    legal_reserve_amount,
    moving_average_inventory,
    periodic_average_inventory,
    reserve_shortfall,
    shrinkage_loss,
    valuation_loss,
)
```

<!-- replay: add practice/chapter05/test_inventory.py -->
```python
def test_準備金は配当の10分の1を積み立てる() -> None:
    assert (
        legal_reserve_amount(dividend=1_000_000, capital=10_000_000, reserves=0)
        == 100_000
    )


def test_準備金の計算の1円未満は切り捨てる() -> None:
    assert legal_reserve_amount(dividend=19, capital=10_000_003, reserves=0) == 1
    shortfall = reserve_shortfall(capital=10_000_003, reserves=0)
    assert shortfall == 2_500_000
    assert isinstance(shortfall, int)
    assert isinstance(legal_reserve_amount(19, 10_000_003, 0), int)


def test_準備金は資本金の4分の1までの不足分を超えて積み立てない() -> None:
    assert legal_reserve_amount(1_000_000, 10_000_000, 2_450_000) == 50_000


@pytest.mark.parametrize("reserves", [2_500_000, 3_000_000])
def test_準備金が資本金の4分の1以上なら積み立てない(reserves: int) -> None:
    assert legal_reserve_amount(1_000_000, 10_000_000, reserves) == 0


@pytest.mark.parametrize(
    ("reserves", "expected"), [(0, 2_500_000), (2_500_000, 0), (2_600_000, 0)]
)
def test_準備金の不足額は資本金の4分の1までの残り(reserves: int, expected: int) -> None:
    assert reserve_shortfall(capital=10_000_000, reserves=reserves) == expected
```

<!-- replay: add practice/chapter05/inventory.py -->
```python
def reserve_shortfall(capital: int, reserves: int) -> int:
    """準備金が、資本金の 4 分の 1 に達するまでの不足額を返す。"""
    return max(capital // 4 - reserves, 0)


def legal_reserve_amount(dividend: int, capital: int, reserves: int) -> int:
    """剰余金の配当のときに、準備金に積み立てる額を返す。

    reserves は資本準備金と利益準備金の合計。配当の 10 分の 1 と、
    資本金の 4 分の 1 までの不足額の、小さい方を積み立てる。
    """
    return min(dividend // 10, reserve_shortfall(capital, reserves))
```

<!-- replay: run -->
```text
41 passed
```

### Refactor

`check_move` と `reserve_shortfall` に分けたので、同じ条件を何度も書かずに済んでいます。完成形は `lib/chapter05/inventory.py` です。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter05
```

```text
44 passed
```

### 予想の答え合わせ

`practice/chapter05/answer.py` に保存して、`uv run python -m practice.chapter05.answer` で実行します。

```python
from lib.chapter05.inventory import (
    fifo_inventory,
    legal_reserve_amount,
    moving_average_inventory,
    periodic_average_inventory,
)

moves = [("in", 10, 100), ("in", 10, 130), ("out", 15, 0), ("in", 5, 160)]
print(fifo_inventory(moves))
print(moving_average_inventory(moves))
print(periodic_average_inventory(moves))
print(legal_reserve_amount(1_000_000, 10_000_000, 2_450_000))
```

```text
1450
1375
1240
50000
```

- 1 つ目の問い: 残るのは 130 円の 5 個と 160 円の 5 個で、1,450 円です
- 2 つ目の問い: 先入先出法（1,450 円）です。仕入れの値段が上がり続けるこの例では、新しい高い値段の商品が残るからです
- 3 つ目の問い: 不足額は 2,500,000 − 2,450,000 = 50,000 円で、配当の 10 分の 1（100,000 円）より小さいので、50,000 円です

### ノートブックで試す

`notebooks/ch05_control_flow_and_inventory.ipynb` を開き、配当・資本金・準備金をスライダーで動かします。積立額が「配当の 10 分の 1」で決まる場合と、「不足額」で決まる場合を切り替えてみます。

## 5.5 規則で言うと

1. **同じ確認は 1 か所に書く**（`check_move`）
2. **「どちらか少ない方」は `min`、「マイナスにしない」は `max`**
3. **同じ約束を持つ関数は、まとめてテストする**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 移動平均法と総平均法 | 移動平均法は仕入れのたびに、総平均法は期間の終わりに 1 回、平均を求めます |
| 棚卸減耗費と商品評価損 | 減耗は数量の不足、評価損は単価の値下がりです |
| 準備金の判定 | 利益準備金だけでなく、資本準備金との合計で判定します |

**このモデルが成り立たない場面**: 数量がマイナスの取引は確かめていません。返品や、実地の数量が帳簿より多い場合も扱いません。配当では、分配できる額の制限や、積立先の配分を計算していません。

## 5.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 3 つの方法の考え方を、それぞれ 1 行で書いてください |
| 生成 | 仕入れの数量の合計を返す関数 `total_received` を、テストから書いてください |
| 多様 | 仕入れの値段が**下がり続ける**例（10 個 @130 円、10 個 @100 円、15 個の払い出し）で、先入先出法と移動平均法の期末の在庫を求め、大小を比べてください |
| 交互 | 第 2 章の復習です。予想の例で、15 個を 1 個 200 円で売ったとします。先入先出法の売上総利益はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 5.3 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def total_received(moves: list[Move]) -> int:
        return sum(quantity for kind, quantity, _ in moves if kind == "in")


    def test_仕入れの数量の合計() -> None:
        assert total_received([("in", 3, 10), ("out", 1, 0), ("in", 2, 10)]) == 5
    ```

    **多様**: 先入先出法は 500 円、移動平均法は 575 円です。値段が下がる場面では、先入先出法の方が小さくなります。

    ```python
    def test_多様の解答() -> None:
        moves = [("in", 10, 130), ("in", 10, 100), ("out", 15, 0)]
        assert fifo_inventory(moves) == 500
        assert moving_average_inventory(moves) == 575
    ```

    **交互**: 仕入の合計 3,100 円から期末の在庫 1,450 円を引くと、売上原価は 1,650 円です。売上高 3,000 円との差の 1,350 円が売上総利益です。

    ```python
    def test_交互の解答() -> None:
        moves = [("in", 10, 100), ("in", 10, 130), ("out", 15, 0), ("in", 5, 160)]
        cost = cost_of_goods_sold(moves, fifo_inventory(moves))
        assert gross_profit(15 * 200, cost) == 1_350
    ```

## 5.7 振り返り

- `while` が終わらなくなるのは、どんなときですか
- 値上がりの場面と値下がりの場面で、方法による利益の違いはどうなりますか

## 5.8 まとめ

- 在庫の 3 つの計算方法を、条件分岐と繰り返しで作った
- 準備金の積立額を、`min` と `max` で表した

[第 6 章](06-modules-and-statements.md) では、これまでの関数を組み合わせて、財務諸表を作る一巡を行います。
