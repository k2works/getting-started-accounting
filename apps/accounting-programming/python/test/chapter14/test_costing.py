import pandas as pd
import pytest

from lib.chapter14.costing import (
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


def test_材料費は期首と仕入の合計から期末を引く() -> None:
    assert material_cost(beginning=100, purchases=500, ending=150) == 450


def test_当期総製造費用は材料費と労務費と経費の合計() -> None:
    assert total_manufacturing_cost(material=450, labor=300, expenses=250) == 1_000


def test_当期製品製造原価は仕掛品の増減を調整する() -> None:
    assert cost_of_goods_manufactured(1_000, wip_start=200, wip_end=150) == 1_050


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


@pytest.mark.parametrize("method", [average_method, fifo_method])
def test_加工の換算量が0でも計算できる(method) -> None:  # type: ignore[no-untyped-def]
    # 全部が仕掛品で、進捗度が 0。加工費は発生していない
    data = ProcessData(0, 0, 0, 0, 100, 1_000, 0, 100, 0)
    assert method(data) == (0, 1_000)
    # 数量が 1 個でも計算できる
    assert method(ProcessData(0, 0, 0, 0, 1, 500, 0, 1, 0)) == (0, 500)
