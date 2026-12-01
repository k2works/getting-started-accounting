"""第 19 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter19.plot import plot_dividend_discount
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, IntRange, NotebookSpec

NAME = "ch19_cost_of_capital_and_valuation"

DIVIDEND_DISCOUNT = Interaction(
    plot_dividend_discount,
    {
        "next_dividend": IntRange(10, 200, 10, "1 年後の配当（円）"),
        "cost_of_equity": FloatRange(0.03, 0.15, 0.01, "株主資本コスト"),
        "growth": FloatRange(0.0, 0.1, 0.01, "配当の成長率"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(19, "資本コストと企業価値", "19-cost-of-capital-and-valuation"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
next_dividend = 50      # 1 年後の 1 株当たり配当（円）
cost_of_equity = 0.08   # 株主資本コスト。0.03 から 0.15 まで、0.01 刻み
growth = 0.03           # 配当の成長率。0.00 から 0.10 まで、0.01 刻み
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter11.cash_flow import load_company
from lib.chapter19.valuation import company_wacc

wacc_fy3 = company_wacc(load_company(), "FY3", cost_of_equity, tax_rate=0.30)
print(f"架空の会社の FY3 の WACC（仮の税率 30%）: {wacc_fy3:.2%}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter19.plot import plot_dividend_discount

display(plot_dividend_discount(next_dividend, cost_of_equity, growth))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n成長率を株主資本コストに近づけると理論株価が急に大きくなり、成長率が資本コスト以上になると計算できなくなります。"
        ),
        DIVIDEND_DISCOUNT.cell(),
        markdown(
            """
## 試してみよう

- 初期値（配当 50 円、資本コスト 8%、成長率 3%）では、理論株価は 1,000 円です
- 成長率を 0% にすると、625 円になります
- 成長率を 0.08 以上にすると、図の上に Not defined（計算できない）と表示され、点は描かれません
"""
        ),
    ]


SPEC = NotebookSpec(cells, (DIVIDEND_DISCOUNT,))
