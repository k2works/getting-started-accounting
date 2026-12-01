"""第 13 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter13.plot import plot_liquidity
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch13_safety_productivity_and_stocks"

LIQUIDITY = Interaction(
    plot_liquidity,
    {
        "cash": IntRange(0, 30_000, 1_000, "現金"),
        "receivables": IntRange(0, 40_000, 1_000, "売上債権"),
        "inventories": IntRange(0, 40_000, 1_000, "棚卸資産"),
        "current_liabilities": IntRange(0, 60_000, 1_000, "流動負債"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(
            13,
            "安全性・生産性・株価の指標",
            "13-safety-productivity-and-stock-indicators",
        ),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
cash = 9_000                  # 現金（千円）
receivables = 22_000          # 売上債権（千円）
inventories = 17_000          # 棚卸資産（千円）
current_liabilities = 27_000  # 流動負債（千円）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter11.cash_flow import load_company
from lib.chapter13.indicators import productivity, safety_ratios, stock_indicators

data = load_company()
display(safety_ratios(data).round(3))
display(productivity(data).round(3))
display(stock_indicators(data).round(3))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter13.plot import plot_liquidity

display(plot_liquidity(cash, receivables, inventories, current_liabilities))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n流動資産の内訳と流動負債を動かして、2 つの比率の違いを確かめます。"
        ),
        LIQUIDITY.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、流動比率は約 178%、当座比率は約 115% です
- 棚卸資産を 0 にすると、流動比率と当座比率は同じになります
- 流動負債を 0 にすると、比率は計算できないと表示されます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (LIQUIDITY,))
