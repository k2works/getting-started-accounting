"""第 17 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter17.plot import plot_goodwill
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch17_merge_and_consolidation"

GOODWILL = Interaction(
    plot_goodwill,
    {
        "acquisition_cost": IntRange(0, 1_500, 50, "取得原価"),
        "ownership_percent": IntRange(55, 100, 5, "持分の割合（%）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(17, "合併ののれんと連結会計", "17-consolidation-and-goodwill"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
acquisition_cost = 700    # 子会社の株式の取得原価
ownership_percent = 80    # 取得した持分の割合（%）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter17.consolidation import goodwill, non_controlling_interest

difference = goodwill(acquisition_cost, 700, ownership_percent)
name = "のれん" if difference >= 0 else "負ののれん"
print(f"{name}: {abs(difference):,}")
print(f"非支配株主持分: {non_controlling_interest(700, ownership_percent):,}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter17.plot import plot_goodwill

display(plot_goodwill(acquisition_cost, ownership_percent))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n取得原価と持分の割合を動かします。子会社の時価の純資産は 700 です。"
        ),
        GOODWILL.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、のれんは 140、非支配株主持分は 140 です
- 取得原価を 500 にすると、負ののれん 60 になり、棒が 0 より下に伸びます
- 持分を 100% にすると、非支配株主持分は 0 になります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (GOODWILL,))
