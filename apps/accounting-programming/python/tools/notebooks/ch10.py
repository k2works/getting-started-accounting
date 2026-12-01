"""第 10 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter10.plot import plot_internal_rates
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch10_scipy_and_investment_appraisal"

INTERNAL_RATES = Interaction(
    plot_internal_rates,
    {
        "investment": IntRange(500, 2_000, 100, "投資額"),
        "first": IntRange(0, 3_000, 100, "1 年後の現金"),
        "second": IntRange(-2_600, 2_000, 20, "2 年後の現金"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(10, "SciPy と投資の評価", "10-scipy-and-investment-appraisal"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
investment = 1_000   # 投資額（万円などの単位は自由）
first = 600          # 1 年後の現金
second = 600         # 2 年後の現金（マイナスは支出）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter10.appraisal import internal_rates, payback_period

flows = [-investment, first, second]
rates = internal_rates(flows)
print("内部収益率:", [f"{r:.2%}" for r in rates] or "なし")
years = payback_period(flows)
print("回収期間:", "回収できない" if years is None else f"{years:.2f} 年")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter10.plot import plot_internal_rates

display(plot_internal_rates(investment, first, second))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n2 年後の現金をマイナスにすると、内部収益率が 2 つになる場合や、なくなる場合があります。"
        ),
        INTERNAL_RATES.cell(),
        markdown(
            """
## 試してみよう

- 初期値（−1,000、600、600）では、内部収益率は 13.07% の 1 つ、回収期間は 1.67 年です
- 1 年後を 2,300、2 年後を −1,320 にすると、内部収益率は 10.00% と 20.00% の 2 つになります
- 1 年後を 3,000、2 年後を −2,500 にすると、内部収益率はありません
"""
        ),
    ]


SPEC = NotebookSpec(cells, (INTERNAL_RATES,))
