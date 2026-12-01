"""第 8 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter08.plot import plot_portfolio
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, NotebookSpec

NAME = "ch08_random_and_risk"

PORTFOLIO = Interaction(
    plot_portfolio,
    {
        "corr": FloatRange(-1.0, 1.0, 0.1, "相関係数"),
        "weight_a": FloatRange(0.0, 1.0, 0.05, "資産 A の組入比率"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(8, "乱数とリスク", "08-random-and-risk"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
corr = 0.0       # 相関係数。-1.0 から 1.0 まで、0.1 刻み
weight_a = 0.5   # 資産 A の組入比率。0.0 から 1.0 まで、0.05 刻み
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter08.risk import portfolio_expected_return, portfolio_std_dev

# 資産 A は期待収益率 10%・標準偏差 20%、資産 B は 4%・10% と仮定する
expected = portfolio_expected_return(weight_a, 0.10, 0.04)
risk = portfolio_std_dev(weight_a, 0.20, 0.10, corr)
print(f"期待収益率: {expected:.2%}")
print(f"リスク（標準偏差）: {risk:.2%}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter08.plot import plot_portfolio

display(plot_portfolio(corr, weight_a))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n相関係数を動かすと曲線の形が変わり、組入比率を動かすと点が曲線の上を移ります。"
        ),
        PORTFOLIO.cell(),
        markdown(
            """
## 試してみよう

- 初期値（相関係数 0、比率 0.5）では、期待収益率は 7.00%、リスクは 11.18% です
- 相関係数を 1.0 にすると、曲線は直線になり、リスクは 15.00% です
- 相関係数を -1.0 にすると、リスクは 5.00% に下がります。比率を 0.35 にすると、さらに小さくなります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (PORTFOLIO,))
