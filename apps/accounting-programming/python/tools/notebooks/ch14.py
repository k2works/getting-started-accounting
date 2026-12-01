"""第 14 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter14.plot import plot_costing_profits
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch14_groupby_and_costing"

COSTING_PROFITS = Interaction(
    plot_costing_profits,
    {
        "produced": IntRange(100, 2_000, 100, "生産量"),
        "sold_percent": IntRange(0, 100, 10, "売れた割合（%）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(14, "原価の集計と原価計算", "14-groupby-and-cost-accounting"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
produced = 1_000    # 生産量（個）
sold_percent = 80   # 生産したうち、売れた割合（%）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter14.costing import absorption_costing_profit, direct_costing_profit

sold = produced * sold_percent // 100
common = (1_000, 600, 200_000, 50_000)  # 単価、変動費、固定製造原価、固定販管費
print(f"直接原価計算: {direct_costing_profit(*common, sold):,} 円")
print(f"全部原価計算: {absorption_costing_profit(*common, produced, sold):,} 円")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter14.plot import plot_costing_profits

display(plot_costing_profits(produced, sold_percent))
"""
        ),
        markdown("## スライダーで動かす\n\n生産量と、売れた割合を動かします。"),
        COSTING_PROFITS.cell(),
        markdown(
            """
## 試してみよう

- 初期値（1,000 個作り、800 個売る）では、直接原価計算の利益は 70,000 円、全部原価計算は 110,000 円です
- 売れた割合を 100% にすると、2 つの利益は同じ 150,000 円になります
- 売れた割合を 80% にしたまま生産量を 2,000 個にすると、差は在庫に含まれる固定製造原価の 40,000 円です
"""
        ),
    ]


SPEC = NotebookSpec(cells, (COSTING_PROFITS,))
