"""第 7 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter07.plot import plot_break_even
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch07_plotting_and_break_even"

BREAK_EVEN = Interaction(
    plot_break_even,
    {
        "fixed_costs": IntRange(0, 5_000_000, 100_000, "固定費"),
        "variable_ratio_percent": IntRange(0, 95, 5, "変動費率（%）"),
        "sales": IntRange(0, 10_000_000, 500_000, "実際の売上高"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(7, "図の描き方と損益分岐点", "07-plotting-and-break-even"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
fixed_costs = 900_000          # 固定費（円）
variable_ratio_percent = 70    # 変動費率（%）。0 から 95 まで、5 刻み
sales = 5_000_000              # 実際の売上高（円）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter07.cvp import break_even_sales, cvp_profit, safety_margin_ratio

break_even = break_even_sales(fixed_costs, variable_ratio_percent)
print(f"損益分岐点の売上高: {break_even:,} 円")
print(f"利益: {cvp_profit(sales, variable_ratio_percent, fixed_costs):,} 円")
if sales > 0:
    print(f"安全余裕率: {safety_margin_ratio(break_even, sales):.1%}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter07.plot import plot_break_even

display(plot_break_even(fixed_costs, variable_ratio_percent, sales))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n固定費、変動費率、実際の売上高を動かして、交わる点の動きを確かめます。"
        ),
        BREAK_EVEN.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、損益分岐点の売上高は 3,000,000 円、利益は 600,000 円、安全余裕率は 40.0% です
- 固定費を 1,200,000 円にすると、損益分岐点は 4,000,000 円になります
- 変動費率を 80% にすると、総費用の線の傾きが大きくなり、損益分岐点は 4,500,000 円になります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (BREAK_EVEN,))
