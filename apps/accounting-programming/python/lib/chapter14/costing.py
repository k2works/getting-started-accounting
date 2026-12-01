"""原価の集計と原価計算。金額は円の整数で、1 円未満は切り捨てる。"""

from dataclasses import dataclass

import pandas as pd


def material_cost(beginning: int, purchases: int, ending: int) -> int:
    """材料費 = 期首の棚卸高 + 当期の仕入高 − 期末の棚卸高。"""
    return beginning + purchases - ending


def total_manufacturing_cost(material: int, labor: int, expenses: int) -> int:
    """当期総製造費用 = 材料費 + 労務費 + 経費。"""
    return material + labor + expenses


def cost_of_goods_manufactured(total_cost: int, wip_start: int, wip_end: int) -> int:
    """当期製品製造原価 = 期首仕掛品 + 当期総製造費用 − 期末仕掛品。"""
    return wip_start + total_cost - wip_end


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
