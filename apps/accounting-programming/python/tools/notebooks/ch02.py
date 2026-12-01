"""第 2 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter02.plot import plot_profits
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch02_data_types_and_variables"

PROFITS = Interaction(
    plot_profits,
    {
        "sales": IntRange(0, 10_000_000, 500_000, "売上高"),
        "cost_of_sales": IntRange(0, 10_000_000, 500_000, "売上原価"),
        "selling_expenses": IntRange(0, 5_000_000, 100_000, "販管費"),
        "non_operating_expenses": IntRange(0, 1_000_000, 50_000, "営業外費用"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(2, "型と変数", "02-data-types-and-variables"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
sales = 5_000_000                  # 売上高（円）
cost_of_sales = 3_000_000          # 売上原価（円）
selling_expenses = 1_200_000       # 販売費及び一般管理費（円）
non_operating_expenses = 100_000   # 営業外費用（円）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter02.income_statement import (
    gross_profit,
    operating_profit,
    ordinary_profit,
    profit_to_sales_ratio,
)

gross = gross_profit(sales, cost_of_sales)
operating = operating_profit(gross, selling_expenses)
ordinary = ordinary_profit(operating, 0, non_operating_expenses)
print(f"売上総利益 {gross:,} 円、営業利益 {operating:,} 円、経常利益 {ordinary:,} 円")
if sales > 0:
    print(f"営業利益の割合: {profit_to_sales_ratio(operating, sales):.1%}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter02.plot import plot_profits

display(plot_profits(sales, cost_of_sales, selling_expenses, non_operating_expenses))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n4 つの金額を動かすと、どの利益から下が変わるかを確かめます。"
        ),
        PROFITS.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、売上総利益 2,000,000 円、営業利益 800,000 円、経常利益 700,000 円です
- 販売費及び一般管理費を 2,100,000 円にすると、営業利益は −100,000 円になり、棒が 0 より下に伸びます
- 営業利益の割合は、初期値では 16.0% です。売上原価だけを 3,500,000 円にして、割合の変化を見ます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (PROFITS,))
