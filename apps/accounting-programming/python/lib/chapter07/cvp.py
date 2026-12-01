"""損益分岐点分析（CVP）。金額は円の整数、変動費率は整数のパーセント。"""


def check_variable_ratio(variable_ratio_percent: int) -> None:
    """変動費率が 0 以上 100 未満であることを確かめる。"""
    if not 0 <= variable_ratio_percent < 100:
        raise ValueError("変動費率は 0 以上 99 以下のパーセントにする")


def cvp_profit(sales: int, variable_ratio_percent: int, fixed_costs: int) -> int:
    """利益 = 売上高 − 変動費 − 固定費。変動費の 1 円未満は切り捨てる。"""
    check_variable_ratio(variable_ratio_percent)
    variable_costs = sales * variable_ratio_percent // 100
    return sales - variable_costs - fixed_costs


def target_sales(
    fixed_costs: int, target_profit: int, variable_ratio_percent: int
) -> int:
    """目標の利益に必要な売上高 =（固定費 + 目標利益）÷（1 − 変動費率）。

    1 円未満は切り上げる。
    """
    check_variable_ratio(variable_ratio_percent)
    needed = (fixed_costs + target_profit) * 100
    # // は切り下げなので、符号を 2 回反対にして切り上げる
    return -(-needed // (100 - variable_ratio_percent))


def break_even_sales(fixed_costs: int, variable_ratio_percent: int) -> int:
    """損益分岐点の売上高。目標の利益が 0 の場合にあたる。"""
    return target_sales(fixed_costs, 0, variable_ratio_percent)


def break_even_ratio(break_even: int, actual_sales: int) -> float:
    """損益分岐点比率 = 損益分岐点の売上高 ÷ 実際の売上高。"""
    if actual_sales <= 0:
        raise ValueError("実際の売上高は 1 円以上でなければならない")
    return break_even / actual_sales


def safety_margin_ratio(break_even: int, actual_sales: int) -> float:
    """安全余裕率 = 1 − 損益分岐点比率。"""
    return 1 - break_even_ratio(break_even, actual_sales)


def high_low(records: list[tuple[int, int]]) -> tuple[float, float]:
    """高低点法で、(変動費率, 固定費) を推定する。

    records は (売上高, 総費用) の並び。売上高が最大の期と最小の期の 2 点を使う。
    """
    if len({sales for sales, _ in records}) < 2:
        raise ValueError("売上高の違う期が 2 期以上必要")
    low_sales, low_cost = min(records)
    high_sales, high_cost = max(records)
    variable_ratio = (high_cost - low_cost) / (high_sales - low_sales)
    return variable_ratio, high_cost - variable_ratio * high_sales


def segment_contribution(
    sales: int, variable_costs: int, traceable_fixed_costs: int
) -> int:
    """セグメントの貢献利益 = 売上高 − 変動費 − 個別固定費。"""
    return sales - variable_costs - traceable_fixed_costs


def company_profit(contributions: list[int], common_fixed_costs: int) -> int:
    """会社全体の利益 = 貢献利益の合計 − 共通固定費。"""
    return sum(contributions) - common_fixed_costs
