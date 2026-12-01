"""第 20 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter20.plot import plot_option_profit
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch20_options_and_forwards"

OPTION_PROFIT = Interaction(
    plot_option_profit,
    {
        "strike": IntRange(100, 200, 5, "行使価格"),
        "premium": IntRange(0, 20, 1, "オプション料"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(20, "デリバティブ", "20-derivatives"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
strike = 150    # 行使価格（1 単位当たり）
premium = 3     # オプション料（1 単位当たり）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter20.derivatives import option_profit

for spot in (140, 150, 160):
    profit = int(option_profit("call", "buy", spot, strike, premium))
    print(f"満期の価格 {spot}: コールの買い手の損益 {profit}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter20.plot import plot_option_profit

display(plot_option_profit(strike, premium))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n行使価格とオプション料を動かして、損益の線の折れる位置と高さを確かめます。"
        ),
        OPTION_PROFIT.cell(),
        markdown(
            """
## 試してみよう

- 初期値（行使価格 150、オプション料 3）では、価格 160 のコールの買い手の損益は 7、140 では -3 です
- オプション料を 0 にすると、買い手の損失はなくなります
- 行使価格を上げると、コールの線が右にずれます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (OPTION_PROFIT,))
