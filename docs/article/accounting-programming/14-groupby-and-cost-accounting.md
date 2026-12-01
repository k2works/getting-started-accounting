---
type: Article
title: "第 14 章: 原価の集計と原価計算"
description: "pandas の groupby で個別原価を集計し、製造原価報告書の金額、総合原価計算（平均法・先入先出法）、直接原価計算と全部原価計算の利益の差を計算する。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 14 章: 原価の集計と原価計算

## 14.1 この章の地図

製品を 1 つ作るのに、いくらかかったかを計算します。作り方によって集計の方法が違うことと、**同じ販売量でも、計算の方法で利益が変わる**ことを確かめます。

![直接原価計算と全部原価計算の利益](images/ch14-costing-profits.png)

図の読み方です。左の棒が直接原価計算の営業利益、右の棒が全部原価計算の営業利益です。タイトルに、生産量（Produced）と販売量（sold）が出ます。図は、仮の値の例です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 材料費、製造原価報告書、個別原価計算、総合原価計算、直接原価計算 |
| 新しく使う Python | pandas の `groupby`（グループごとの集計） |
| ファイル | `lib/chapter14/costing.py`、`lib/chapter14/plot.py`、`test/chapter14/` |
| 前提 | [第 11 章](11-pandas-and-cash-flow.md) の pandas、[第 7 章](07-plotting-and-break-even.md) の変動費と固定費 |

| 会計の言葉 | コードの名前 |
| :--- | :--- |
| 当期総製造費用、当期製品製造原価 | `total_manufacturing_cost`、`cost_of_goods_manufactured` |
| 個別原価計算、製造間接費の配賦 | `job_costs`、`allocate_overhead` |
| 完成品換算量、総合原価計算 | `equivalent_units`、`average_method`、`fifo_method` |
| 直接原価計算・全部原価計算の利益 | `direct_costing_profit`、`absorption_costing_profit` |

## 14.2 予想する

1. 材料の期首の棚卸高が 100、当期の仕入が 500、期末の棚卸高が 150 のとき、材料費はいくらですか
2. 作りかけの製品（仕掛品）が 200 個あり、加工が 50% まで進んでいます。完成品に換算すると、何個分ですか
3. 販売単価 1,000 円、1 個の変動費 600 円、固定製造原価 200,000 円、固定販管費 50,000 円です。1,000 個を作って 800 個を売りました。固定製造原価の扱いを変えると、利益は変わるでしょうか

## 14.3 原価計算の考え方

### 原価の分類

| 分け方 | 種類 |
| :--- | :--- |
| 何を使ったか（費目別） | 材料費、労務費、経費 |
| 製品との関係 | **製造直接費**（どの製品のためか分かる）、**製造間接費**（複数の製品に共通する） |
| どの活動の費用か | 製造原価と、販売費及び一般管理費。2 つを合わせて**総原価** |

材料費は、「期首の棚卸高 + 当期の仕入高 − 期末の棚卸高」で求めます。製造にかかった費用の流れは、次のとおりです。これをまとめた表が**製造原価報告書**です。

1. 当期総製造費用 = 材料費 + 労務費 + 経費
2. 当期製品製造原価 = 期首仕掛品 + 当期総製造費用 − 期末仕掛品
3. 当期製品製造原価は、損益計算書の売上原価の計算につながる

### 作り方と、原価計算の方法

| 方法 | 向いている作り方 | 集計の単位 |
| :--- | :--- | :--- |
| 個別原価計算 | 注文ごとに作る（受注生産） | **製造指図書**（注文ごとの番号） |
| 総合原価計算 | 同じ製品を大量に作る | 1 か月などの期間 |

個別原価計算では、直接費はそのまま指図書に集計し、製造間接費は、作業時間などの**配賦基準**の割合で配ります。

総合原価計算では、1 か月の原価を、完成品と**月末の仕掛品**に分けます。作りかけは、加工の進み具合（**進捗度**）で、完成品に換算します。この章では、**材料は工程の始点で投入し、加工費は進捗度に比例して発生する**と仮定します。そのため、材料費は数量で、加工費は完成品換算量で分けます。

| 方法 | 月末の仕掛品の評価 |
| :--- | :--- |
| 平均法 | 月初の仕掛品の原価と当月の原価を合わせて、平均の単価を使う |
| 先入先出法 | 月初の仕掛品から先に完成すると考え、当月の原価だけの単価を使う |

### 直接原価計算と全部原価計算

**直接原価計算**は、原価を変動費と固定費に分け、**固定製造原価を、全額その期の費用**にします。売上高 − 変動費 = 限界利益、限界利益 − 固定費 = 営業利益です。**全部原価計算**は、固定製造原価も製品の原価に含めるので、売れ残った分の固定費は、在庫として次の期に持ち越します。直接原価計算は、社内の意思決定や第 7 章の CVP 分析に役立ちます。外部に報告する財務諸表では、全部原価計算を使うのが原則です。

この章の用語と計算の手順は、一般的な原価計算の考え方を、学習用に簡単にしたものです。企業会計審議会の「原価計算基準」の原文は、確認していません。

## 14.4 プログラミング

1 円未満の端数は、切り捨てます（学習用の仮定です）。

### Red と Green: 製造原価の流れ

`practice/chapter14/` を作り、`test_costing.py` を書きます。

<!-- replay: imports practice/chapter14/test_costing.py -->
```python
import pandas as pd
import pytest

from practice.chapter14.costing import (
    cost_of_goods_manufactured,
    material_cost,
    total_manufacturing_cost,
)
```

<!-- replay: add practice/chapter14/test_costing.py -->
```python
def test_材料費は期首と仕入の合計から期末を引く() -> None:
    assert material_cost(beginning=100, purchases=500, ending=150) == 450


def test_当期総製造費用は材料費と労務費と経費の合計() -> None:
    assert total_manufacturing_cost(material=450, labor=300, expenses=250) == 1_000


def test_当期製品製造原価は仕掛品の増減を調整する() -> None:
    assert cost_of_goods_manufactured(1_000, wip_start=200, wip_end=150) == 1_050
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter14.costing'
```

<!-- replay: add practice/chapter14/costing.py -->
```python
def material_cost(beginning: int, purchases: int, ending: int) -> int:
    """材料費 = 期首の棚卸高 + 当期の仕入高 − 期末の棚卸高。"""
    return beginning + purchases - ending


def total_manufacturing_cost(material: int, labor: int, expenses: int) -> int:
    """当期総製造費用 = 材料費 + 労務費 + 経費。"""
    return material + labor + expenses


def cost_of_goods_manufactured(total_cost: int, wip_start: int, wip_end: int) -> int:
    """当期製品製造原価 = 期首仕掛品 + 当期総製造費用 − 期末仕掛品。"""
    return wip_start + total_cost - wip_end
```

<!-- replay: run -->
```text
3 passed
```

### groupby で指図書ごとに集計する

`groupby` は、同じ値を持つ行をまとめて、グループごとに計算します。

```text
>>> import pandas as pd
>>> r = pd.DataFrame(
...     [("J1", "material", 300), ("J2", "material", 500),
...      ("J1", "labor", 200), ("J1", "material", 100)],
...     columns=["job", "element", "amount"],
... )
>>> r.groupby("job")["amount"].sum()
job
J1    600
J2    500
Name: amount, dtype: int64
>>> r.groupby(["job", "element"])["amount"].sum()
job  element 
J1   labor       200
     material    400
J2   material    500
Name: amount, dtype: int64
>>> r.groupby(["job", "element"])["amount"].sum().unstack(fill_value=0)
element  labor  material
job                     
J1         200       400
J2           0       500
```

- `groupby("job")["amount"].sum()` は、「指図書ごとに、金額を合計する」という意味です
- 2 つの列でまとめると、組み合わせごとの合計になります
- `unstack` は、内側の分類を列にして、表の形にします。`fill_value=0` は、組み合わせがない所を 0 にします

<!-- replay: imports practice/chapter14/test_costing.py -->
```python
import pandas as pd
import pytest

from practice.chapter14.costing import (
    allocate_overhead,
    cost_of_goods_manufactured,
    job_costs,
    material_cost,
    total_manufacturing_cost,
)
```

<!-- replay: add practice/chapter14/test_costing.py -->
```python
# 製造指図書ごとの直接費の記録
RECORDS = pd.DataFrame(
    [
        ("J1", "material", 300),
        ("J2", "material", 500),
        ("J1", "labor", 200),
        ("J1", "material", 100),
        ("J2", "labor", 400),
    ],
    columns=["job", "element", "amount"],
)


def test_指図書ごと費目ごとに直接費を集計する() -> None:
    table = job_costs(RECORDS)
    assert table.loc["J1"].to_dict() == {"labor": 200, "material": 400, "total": 600}
    assert table.loc["J2"].to_dict() == {"labor": 400, "material": 500, "total": 900}


def test_発生していない費目は0にする() -> None:
    extra = pd.DataFrame([("J3", "labor", 50)], columns=RECORDS.columns)
    table = job_costs(pd.concat([RECORDS, extra]))
    assert table.loc["J3"].to_dict() == {"labor": 50, "material": 0, "total": 50}


def test_製造間接費は配賦基準の割合で配る() -> None:
    hours = pd.Series({"J1": 30, "J2": 70})
    assert allocate_overhead(1_000, hours).to_dict() == {"J1": 300, "J2": 700}


def test_配賦の端数は最後の指図書に寄せて合計を一致させる() -> None:
    hours = pd.Series({"J1": 1, "J2": 1, "J3": 1})
    result = allocate_overhead(100, hours)
    assert result.to_dict() == {"J1": 33, "J2": 33, "J3": 34}
    assert result.sum() == 100


def test_配賦基準の合計が1でも配賦できる() -> None:
    assert allocate_overhead(100, pd.Series({"J1": 1})).to_dict() == {"J1": 100}
    # 配賦基準が 0 の指図書があってもよい
    hours = pd.Series({"J1": 0, "J2": 5})
    assert allocate_overhead(100, hours).to_dict() == {"J1": 0, "J2": 100}


@pytest.mark.parametrize("hours", [{}, {"J1": 0}, {"J1": 2, "J2": -1}])
def test_配賦基準がないか負なら配賦できない(hours: dict[str, int]) -> None:
    with pytest.raises(ValueError, match="配賦基準"):
        allocate_overhead(100, pd.Series(hours, dtype="int64"))
```

<!-- replay: imports practice/chapter14/costing.py -->
```python
import pandas as pd
```

<!-- replay: add practice/chapter14/costing.py -->
```python
def job_costs(records: pd.DataFrame) -> pd.DataFrame:
    """記録（job, element, amount）を、指図書と費目ごとに集計する（個別原価計算）。"""
    summed = records.groupby(["job", "element"])["amount"].sum()
    table = summed.unstack(fill_value=0)
    table["total"] = table.sum(axis=1)
    return table


def allocate_overhead(overhead: int, basis: pd.Series) -> pd.Series:
    """製造間接費を、配賦基準の割合で配る。端数は最後に寄せて、合計を一致させる。"""
    total = int(basis.sum())
    if total <= 0 or (basis < 0).any():
        raise ValueError("配賦基準は 0 以上で、合計を 1 以上にする")
    allocated = overhead * basis // total
    allocated.iloc[-1] += overhead - allocated.sum()
    return allocated
```

切り捨てた端数をそのままにすると、配った合計が、元の金額より小さくなります。この章では、**端数を最後の指図書に寄せて**、合計を一致させます。`iloc[-1]` は、最後の要素です。

<!-- replay: run -->
```text
11 passed
```

### 総合原価計算

入力の値が多いので、第 6 章で学んだデータクラスにまとめます。完成品の数量は、ほかの値から決まるので、`@property`（呼び出すときに `()` を付けない、計算で求める値）にします。

<!-- replay: imports practice/chapter14/test_costing.py -->
```python
import pandas as pd
import pytest

from practice.chapter14.costing import (
    ProcessData,
    allocate_overhead,
    average_method,
    cost_of_goods_manufactured,
    equivalent_units,
    fifo_method,
    job_costs,
    material_cost,
    total_manufacturing_cost,
)
```

<!-- replay: add practice/chapter14/test_costing.py -->
```python
# 材料は工程の始点で投入し、加工費は進捗度に比例して発生すると仮定する
PROCESS = ProcessData(
    begin_units=200,
    begin_progress=50,
    begin_material=22_000,
    begin_conversion=6_000,
    started_units=800,
    current_material=96_000,
    current_conversion=72_900,
    ending_units=100,
    ending_progress=40,
)


@pytest.mark.parametrize(("progress", "expected"), [(0, 0), (50, 100), (100, 200)])
def test_完成品換算量は数量に進捗度を掛ける(progress: int, expected: int) -> None:
    assert equivalent_units(200, progress) == expected


def test_完成品換算量の端数は切り捨てる() -> None:
    assert equivalent_units(99, 50) == 49


@pytest.mark.parametrize("progress", [-1, 101])
def test_範囲の外の進捗度は受け付けない(progress: int) -> None:
    with pytest.raises(ValueError, match="進捗度"):
        equivalent_units(100, progress)


def test_完成品の数量は期首と当期投入の合計から期末を引く() -> None:
    assert PROCESS.completed_units == 900
    # 作った後は、値を書き換えられない
    with pytest.raises(AttributeError):
        PROCESS.begin_units = 1  # type: ignore[misc]


def test_平均法は期首と当期の原価を合わせて分ける() -> None:
    # 材料費 118,000 ÷ 1,000 個、加工費 78,900 ÷ 940 個
    completed, ending = average_method(PROCESS)
    assert ending == 118_000 * 100 // 1_000 + 78_900 * 40 // 940
    assert completed + ending == 196_900


def test_先入先出法は期末の仕掛品を当期の原価の単価で評価する() -> None:
    # 当期の加工の換算量は 900 + 40 − 100 = 840 個
    completed, ending = fifo_method(PROCESS)
    assert ending == 96_000 * 100 // 800 + 72_900 * 40 // 840
    assert completed + ending == 196_900


def test_期首の仕掛品がなければ2つの方法は一致する() -> None:
    data = ProcessData(0, 0, 0, 0, 800, 96_000, 72_900, 100, 40)
    assert average_method(data) == fifo_method(data)


def test_期末の仕掛品が当期の投入より多いと先入先出法は使えない() -> None:
    data = ProcessData(200, 50, 100, 100, 50, 100, 100, 100, 40)
    with pytest.raises(ValueError, match="当期の投入"):
        fifo_method(data)


@pytest.mark.parametrize(
    "values",
    [(0, 0, 0, 0, 0, 0, 0, 0, 0), (0, 0, 0, 0, 100, 0, 0, 101, 50)],
)
def test_完成品と仕掛品の数量が作れないデータは受け付けない(
    values: tuple[int, ...],
) -> None:
    with pytest.raises(ValueError, match="数量"):
        ProcessData(*values)


@pytest.mark.parametrize("method", [average_method, fifo_method])
def test_加工の換算量が0でも計算できる(method) -> None:  # type: ignore[no-untyped-def]
    # 全部が仕掛品で、進捗度が 0。加工費は発生していない
    data = ProcessData(0, 0, 0, 0, 100, 1_000, 0, 100, 0)
    assert method(data) == (0, 1_000)
    # 数量が 1 個でも計算できる
    assert method(ProcessData(0, 0, 0, 0, 1, 500, 0, 1, 0)) == (0, 500)
```

<!-- replay: imports practice/chapter14/costing.py -->
```python
from dataclasses import dataclass

import pandas as pd
```

<!-- replay: add practice/chapter14/costing.py -->
```python
def equivalent_units(quantity: int, progress_percent: int) -> int:
    """完成品換算量 = 数量 × 進捗度（パーセント）。"""
    if not 0 <= progress_percent <= 100:
        raise ValueError("進捗度は 0 以上 100 以下のパーセントにする")
    return quantity * progress_percent // 100


@dataclass(frozen=True)
class ProcessData:
    """総合原価計算の 1 か月分。材料は始点で投入し、加工費は進捗度に比例する。"""

    begin_units: int
    begin_progress: int
    begin_material: int
    begin_conversion: int
    started_units: int
    current_material: int
    current_conversion: int
    ending_units: int
    ending_progress: int

    def __post_init__(self) -> None:
        if self.begin_units + self.started_units <= 0 or self.completed_units < 0:
            raise ValueError("期首・当期投入・期末の数量が合わない")

    @property
    def completed_units(self) -> int:
        return self.begin_units + self.started_units - self.ending_units

    @property
    def total_cost(self) -> int:
        return (
            self.begin_material
            + self.begin_conversion
            + self.current_material
            + self.current_conversion
        )


def _share(cost: int, part: int, whole: int) -> int:
    """cost のうち、whole の中の part の分。whole が 0 なら 0。"""
    return cost * part // whole if whole > 0 else 0


def average_method(data: ProcessData) -> tuple[int, int]:
    """平均法の (完成品原価, 期末仕掛品原価)。"""
    ending_eq = equivalent_units(data.ending_units, data.ending_progress)
    material = _share(
        data.begin_material + data.current_material,
        data.ending_units,
        data.completed_units + data.ending_units,
    )
    conversion = _share(
        data.begin_conversion + data.current_conversion,
        ending_eq,
        data.completed_units + ending_eq,
    )
    ending = material + conversion
    return data.total_cost - ending, ending


def fifo_method(data: ProcessData) -> tuple[int, int]:
    """先入先出法の (完成品原価, 期末仕掛品原価)。

    期末の仕掛品は、当期に投入した分から残ると仮定する。
    """
    if data.ending_units > data.started_units:
        raise ValueError("期末の仕掛品が当期の投入より多い場合は扱わない")
    ending_eq = equivalent_units(data.ending_units, data.ending_progress)
    current_eq = (
        data.completed_units
        + ending_eq
        - equivalent_units(data.begin_units, data.begin_progress)
    )
    material = _share(data.current_material, data.ending_units, data.started_units)
    conversion = _share(data.current_conversion, ending_eq, current_eq)
    ending = material + conversion
    return data.total_cost - ending, ending
```

- 先入先出法の加工の換算量は、「完成品 + 月末仕掛品の換算量 − 月初仕掛品の換算量」で、**当月に行った加工**の量です
- 完成品の原価は、全体から月末仕掛品の原価を引いて求めます。切り捨ての端数は、完成品の側に入り、合計は変わりません
- 加工の換算量が 0 のときは、0 で割れないので、`_share` が 0 を返します

<!-- replay: run -->
```text
26 passed
```

### 直接原価計算と全部原価計算

<!-- replay: imports practice/chapter14/test_costing.py -->
```python
import pandas as pd
import pytest

from practice.chapter14.costing import (
    ProcessData,
    absorption_costing_profit,
    allocate_overhead,
    average_method,
    cost_of_goods_manufactured,
    direct_costing_profit,
    equivalent_units,
    fifo_method,
    job_costs,
    material_cost,
    total_manufacturing_cost,
)
```

<!-- replay: add practice/chapter14/test_costing.py -->
```python
# 販売単価 1,000 円、1 個の変動費 600 円、固定製造原価 200,000 円、固定販管費 50,000 円
PRICES = {
    "price": 1_000,
    "unit_variable_cost": 600,
    "fixed_manufacturing": 200_000,
    "fixed_selling": 50_000,
}


def test_直接原価計算は固定製造原価を全額その期の費用にする() -> None:
    assert direct_costing_profit(sold=800, **PRICES) == 70_000


def test_全部原価計算は売れた分の固定製造原価だけを費用にする() -> None:
    assert absorption_costing_profit(produced=1_000, sold=800, **PRICES) == 110_000


def test_2つの利益の差は在庫に含まれる固定製造原価() -> None:
    absorption = absorption_costing_profit(produced=1_000, sold=800, **PRICES)
    direct = direct_costing_profit(sold=800, **PRICES)
    assert absorption - direct == 200_000 * 200 // 1_000


@pytest.mark.parametrize("units", [1, 1_000])
def test_作った分がすべて売れれば2つの利益は同じ(units: int) -> None:
    assert absorption_costing_profit(
        produced=units, sold=units, **PRICES
    ) == direct_costing_profit(sold=units, **PRICES)


def test_何も売れなくても全部原価計算を計算できる() -> None:
    assert absorption_costing_profit(produced=10, sold=0, **PRICES) == -50_000
    # 固定製造原価 100 円を 3 個に分けると、1 個分は 33 円に切り捨てる
    profit = absorption_costing_profit(1_000, 600, 100, 0, produced=3, sold=1)
    assert profit == 367
    assert isinstance(profit, int)


@pytest.mark.parametrize(("produced", "sold"), [(0, 0), (10, -1), (10, 11)])
def test_生産量と販売量がおかしければ受け付けない(produced: int, sold: int) -> None:
    with pytest.raises(ValueError, match="販売量"):
        absorption_costing_profit(produced=produced, sold=sold, **PRICES)
```

`**PRICES` は、辞書の中身を、名前付きの引数として渡す書き方です。

<!-- replay: add practice/chapter14/costing.py -->
```python
def direct_costing_profit(
    price: int,
    unit_variable_cost: int,
    fixed_manufacturing: int,
    fixed_selling: int,
    sold: int,
) -> int:
    """直接原価計算の営業利益。固定製造原価は、全額その期の費用にする。"""
    contribution = (price - unit_variable_cost) * sold
    return contribution - fixed_manufacturing - fixed_selling


def absorption_costing_profit(
    price: int,
    unit_variable_cost: int,
    fixed_manufacturing: int,
    fixed_selling: int,
    produced: int,
    sold: int,
) -> int:
    """全部原価計算の営業利益（期首の在庫はないと仮定する）。

    固定製造原価は、売れた分だけを費用にし、残りは期末の在庫に含める。
    """
    if produced <= 0 or not 0 <= sold <= produced:
        raise ValueError("販売量は 0 以上、生産量（1 以上）以下にする")
    contribution = (price - unit_variable_cost) * sold
    return contribution - fixed_manufacturing * sold // produced - fixed_selling
```

<!-- replay: run -->
```text
35 passed
```

### Refactor

完成形は `lib/chapter14/costing.py` です。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter14
```

```text
37 passed
```

### 予想の答え合わせ

`practice/chapter14/answer.py` に保存して、`uv run python -m practice.chapter14.answer` で実行します。

```python
from lib.chapter14.costing import (
    absorption_costing_profit,
    direct_costing_profit,
    equivalent_units,
    material_cost,
)

print(material_cost(100, 500, 150))
print(equivalent_units(200, 50))
common = (1_000, 600, 200_000, 50_000)
print(direct_costing_profit(*common, 800))
print(absorption_costing_profit(*common, 1_000, 800))
```

```text
450
100
70000
110000
```

- 1 つ目の問い: 450 です
- 2 つ目の問い: 100 個分です
- 3 つ目の問い: **変わります**。全部原価計算の方が 40,000 円多くなります。売れ残った 200 個に含まれる固定製造原価（200,000 × 200 ÷ 1,000）を、在庫として次の期に持ち越すからです

### ノートブックで試す

`notebooks/ch14_groupby_and_costing.ipynb` を開き、生産量と、売れた割合をスライダーで動かします。すべて売れたときに、2 つの棒が同じ高さになることを確かめます。

## 14.5 規則で言うと

1. **配った金額の合計は、元の金額に一致させる**
2. **材料費と加工費は、分けて計算する**（投入のしかたが違う）
3. **利益を比べるときは、固定製造原価の扱いを確かめる**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 当期総製造費用と当期製品製造原価 | 後者は、仕掛品の増減を調整した、完成した製品の原価です |
| 数量と完成品換算量 | 加工費は、進み具合を反映した換算量で分けます |
| 限界利益と売上総利益 | 限界利益は変動費だけを引き、売上総利益は固定製造原価も引きます（全部原価計算の場合） |

**このモデルが成り立たない場面**: 材料を途中で投入する場合、仕損や減損が出る場合、工程が 2 つ以上ある場合は扱っていません。全部原価計算の関数は、期首の在庫がないと仮定しています。製造間接費の配賦基準の選び方で、製品ごとの原価は変わります。

## 14.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 当期製品製造原価の式を書いてください |
| 生成 | 指図書ごとの原価の表と、指図書ごとの作業時間から、製造間接費を配った後の合計を返す関数 `job_total_cost` を、テストから書いてください |
| 多様 | 完成品 800 個、月末仕掛品 200 個（進捗度 25%）、月初の仕掛品はなし。材料費 100,000 円、加工費 85,000 円のとき、月末仕掛品の原価を、手で計算してから確かめてください |
| 交互 | 第 7 章の復習です。14.2 の 3 の条件で、固定費の合計を使って、損益分岐点の販売量（個）を求めてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 14.3 の流れと見比べます。

    **生成**: 実装の例です。

    ```python
    def job_total_cost(
        direct: pd.DataFrame, hours: pd.Series, overhead: int
    ) -> pd.Series:
        return direct["total"] + allocate_overhead(overhead, hours)


    def test_直接費に製造間接費の配賦を足す() -> None:
        direct = pd.DataFrame({"total": [600, 900]}, index=["J1", "J2"])
        hours = pd.Series({"J1": 1, "J2": 3})
        result = job_total_cost(direct, hours, 400)
        assert result.to_dict() == {"J1": 700, "J2": 1_200}
    ```

    **多様**: 材料費は 100,000 × 200 ÷ 1,000 = 20,000 円。加工の換算量は 800 + 50 = 850 個で、85,000 × 50 ÷ 850 = 5,000 円。合計 25,000 円です。

    ```python
    def test_多様の解答() -> None:
        data = ProcessData(0, 0, 0, 0, 1_000, 100_000, 85_000, 200, 25)
        assert average_method(data) == (160_000, 25_000)
    ```

    **交互**: 固定費は 250,000 円、1 個の限界利益は 400 円なので、625 個です。直接原価計算の利益が 0 になります。

    ```python
    def test_交互の解答() -> None:
        assert direct_costing_profit(1_000, 600, 200_000, 50_000, 625) == 0
    ```

## 14.7 振り返り

- 全部原価計算では、生産を増やすと利益が増えることがあります。なぜですか。それは良いことですか
- 配賦基準を変えると、どの製品の原価が変わりますか

## 14.8 まとめ

- 製造原価の流れと、個別・総合の 2 つの原価計算を作った
- `groupby` で、指図書と費目ごとに集計した
- 直接原価計算と全部原価計算の利益の差が、在庫の固定製造原価であることを確かめた

[第 15 章](15-standard-cost-variances.md) では、目標の原価と実際の原価の差を分析します。
