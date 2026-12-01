"""第 4 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter04.plot import plot_book_values
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch04_functions_and_adjustments"

BOOK_VALUES = Interaction(
    plot_book_values,
    {
        "cost": IntRange(100_000, 5_000_000, 100_000, "取得原価"),
        "years": IntRange(2, 10, 1, "耐用年数"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(4, "関数と決算整理", "04-functions-and-adjustments"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
cost = 1_000_000   # 取得原価（円）
years = 5          # 耐用年数（年）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter04.adjustments import declining_book_values, straight_line_book_values

print("定額法:", straight_line_book_values(cost, years))
print("定率法:", declining_book_values(cost, 2000 // years, years))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter04.plot import plot_book_values

display(plot_book_values(cost, years))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n取得原価と耐用年数を動かして、2 つの方法の線を比べます。"
        ),
        BOOK_VALUES.cell(),
        markdown(
            """
## 試してみよう

- 初期値（取得原価 1,000,000 円、5 年）では、1 年後の帳簿価額は、定額法で 800,000 円、定率法（償却率 0.400）で 600,000 円です
- 定率法は、最初の年の償却が大きく、あとの年ほど小さくなります
- この定率法は簡略化したもので、5 年後にも帳簿価額が残ります。税法の定率法とは違います
"""
        ),
    ]


SPEC = NotebookSpec(cells, (BOOK_VALUES,))
