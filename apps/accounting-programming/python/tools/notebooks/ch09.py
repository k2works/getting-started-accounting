"""第 9 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter09.plot import plot_npv_profile
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, IntRange, NotebookSpec

NAME = "ch09_numpy_and_present_value"

NPV_PROFILE = Interaction(
    plot_npv_profile,
    {
        "investment": IntRange(100_000, 2_000_000, 100_000, "投資額"),
        "annual_cash_flow": IntRange(0, 500_000, 10_000, "毎年の受け取り"),
        "rate": FloatRange(0.0, 0.30, 0.01, "割引率"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(9, "NumPy と現在価値", "09-numpy-and-present-value"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
investment = 1_000_000       # 投資額（円）
annual_cash_flow = 250_000   # 5 年間、毎年の期末に受け取る額（円）
rate = 0.05                  # 割引率。0.00 から 0.30 まで、0.01 刻み
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter09.time_value import annuity_factor, net_present_value

flows = [-investment] + [annual_cash_flow] * 5
print(f"年金現価係数（5 年）: {annuity_factor(rate, 5):.4f}")
print(f"正味現在価値: {net_present_value(rate, flows):,.0f} 円")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter09.plot import plot_npv_profile

display(plot_npv_profile(investment, annual_cash_flow, rate))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n割引率を上げると、点が曲線の上を右下に移ります。投資額と受け取りを変えると、曲線が上下します。"
        ),
        NPV_PROFILE.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、年金現価係数は 4.3295、正味現在価値は 82,369 円です
- 割引率を 0.10 にすると、正味現在価値は −52,303 円になり、採用しない判断に変わります
- 割引率を 0 にすると、正味現在価値は単純な合計の 250,000 円です
"""
        ),
    ]


SPEC = NotebookSpec(cells, (NPV_PROFILE,))
