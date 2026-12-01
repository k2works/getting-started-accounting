"""第 11 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter11.plot import plot_operating_cf
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch11_pandas_and_cash_flow"

OPERATING_CF = Interaction(
    plot_operating_cf,
    {
        "receivables_change": IntRange(-5_000, 5_000, 500, "売上債権の増加"),
        "inventories_change": IntRange(-5_000, 5_000, 500, "棚卸資産の増加"),
        "payables_change": IntRange(-5_000, 5_000, 500, "仕入債務の増加"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(11, "pandas とキャッシュ・フロー計算書", "11-pandas-and-cash-flow"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
receivables_change = 4_000   # 売上債権の増加（千円）。減少はマイナス
inventories_change = 2_000   # 棚卸資産の増加（千円）
payables_change = 1_500      # 仕入債務の増加（千円）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter11.cash_flow import cash_flow_statement, load_company

data = load_company()
display(cash_flow_statement(data))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter11.plot import plot_operating_cf

display(plot_operating_cf(receivables_change, inventories_change, payables_change))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n第 2 期の利益と減価償却費は変えずに、3 つの残高の増減を動かします。"
        ),
        OPERATING_CF.cell(),
        markdown(
            """
## 試してみよう

- 計算書の第 2 期は、営業 8,000、投資 -11,500、財務 500 で、現金は 12,000 から 9,000 に減ります（千円）
- スライダーの初期値は第 2 期の実際の増減で、図の小計は 11,000 です
- 売上債権の増加を 0 にすると、小計は 15,000 になります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (OPERATING_CF,))
