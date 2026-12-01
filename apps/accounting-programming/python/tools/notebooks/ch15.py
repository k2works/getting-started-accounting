"""第 15 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter15.plot import plot_material_variance
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch15_standard_cost_variances"

MATERIAL_VARIANCE = Interaction(
    plot_material_variance,
    {
        "actual_price": IntRange(80, 120, 5, "実際の単価"),
        "actual_quantity": IntRange(800, 1_200, 50, "実際の数量"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(15, "標準原価の差異分析", "15-standard-cost-variances"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
actual_price = 110     # 実際の単価（円）。標準は 100 円
actual_quantity = 950  # 実際の数量（kg）。標準は 1,000 kg
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter15.variances import material_variances, variance_label

result = material_variances(100, 1_000, actual_price, actual_quantity)
for name, label in [("price", "価格差異"), ("quantity", "数量差異"), ("total", "合計")]:
    print(f"{label}: {result[name]:,} 円（{variance_label(result[name])}）")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter15.plot import plot_material_variance

display(plot_material_variance(actual_price, actual_quantity))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n実際の単価と数量を動かして、差異の符号と色の変化を確かめます。"
        ),
        MATERIAL_VARIANCE.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、価格差異 9,500 円（不利）、数量差異 -5,000 円（有利）、合計 4,500 円（不利）です
- 単価を 100 円にすると、価格差異は 0 になります
- 単価を 90 円、数量を 1,100 kg にすると、合計は -1,000 円（有利）です
"""
        ),
    ]


SPEC = NotebookSpec(cells, (MATERIAL_VARIANCE,))
