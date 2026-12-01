"""第 1 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter01.plot import plot_balance_sheet
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch01_preparation_and_first_test"

BALANCE_SHEET = Interaction(
    plot_balance_sheet,
    {
        "assets": IntRange(0, 2_000_000, 100_000, "資産（円）"),
        "liabilities": IntRange(0, 2_000_000, 100_000, "負債（円）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(1, "準備とはじめてのテスト", "01-preparation-and-first-test"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
assets = 1_000_000      # 資産（円）。0 から 2,000,000 まで、100,000 刻み
liabilities = 600_000   # 負債（円）。0 から 2,000,000 まで、100,000 刻み
""",
            parameters=True,
        ),
        markdown("## 純資産を求める"),
        code(
            """
from lib.chapter01.balance_sheet import is_balanced, is_insolvent, net_assets

equity = net_assets(assets, liabilities)
print(f"純資産: {equity:,} 円")
print(f"貸借は一致する: {is_balanced(assets, liabilities, equity)}")
print(f"債務超過: {is_insolvent(assets, liabilities)}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter01.plot import plot_balance_sheet

display(plot_balance_sheet(assets, liabilities))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "資産と負債のつまみを動かします。左右の列の高さは、いつも同じになります。"
        ),
        BALANCE_SHEET.cell(),
        markdown(
            """
## 試してみよう

- 初期値（資産 1,000,000 円、負債 600,000 円）では、純資産は 400,000 円です
- 資産を 500,000 円、負債を 800,000 円にすると、純資産は −300,000 円になります。
  図では、足りない 300,000 円が、左の列に「Deficit」として積まれます
- 資産と負債を同じ額にすると、純資産は 0 円です。このときは債務超過ではありません
"""
        ),
    ]


SPEC = NotebookSpec(cells, (BALANCE_SHEET,))
