"""第 18 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter18.plot import plot_security_market_line
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, NotebookSpec

NAME = "ch18_matrix_and_capm"

SECURITY_MARKET_LINE = Interaction(
    plot_security_market_line,
    {
        "risk_free": FloatRange(0.0, 0.05, 0.005, "無リスク利子率"),
        "market_return": FloatRange(0.03, 0.15, 0.01, "市場の期待収益率"),
        "beta": FloatRange(0.0, 2.0, 0.1, "β"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(18, "ポートフォリオと CAPM", "18-portfolio-and-capm"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
risk_free = 0.01       # 無リスク利子率。0.000 から 0.050 まで、0.005 刻み
market_return = 0.06   # 市場の期待収益率。0.03 から 0.15 まで、0.01 刻み
beta = 1.5             # β。0.0 から 2.0 まで、0.1 刻み
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter18.plot import plot_efficient_frontier
from lib.chapter18.portfolio import capm_return

print(f"CAPM の期待収益率: {capm_return(risk_free, beta, market_return):.2%}")
display(plot_efficient_frontier(risk_free))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter18.plot import plot_security_market_line

display(plot_security_market_line(risk_free, market_return, beta))
"""
        ),
        markdown(
            "## スライダーで動かす\n\nβ を動かすと点が直線の上を移り、無リスク利子率と市場の期待収益率を動かすと直線が変わります。"
        ),
        SECURITY_MARKET_LINE.cell(),
        markdown(
            """
## 試してみよう

- 初期値（無リスク 1%、市場 6%、β 1.5）では、期待収益率は 8.50% です
- β を 0 にすると、無リスク利子率の 1.00% になります
- β を 1.0 にすると、市場の期待収益率の 6.00% になります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (SECURITY_MARKET_LINE,))
