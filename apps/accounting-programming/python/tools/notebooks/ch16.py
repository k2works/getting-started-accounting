"""第 16 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter16.plot import plot_tax_effect
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch16_tax_and_deferred_tax"

TAX_EFFECT = Interaction(
    plot_tax_effect,
    {
        "temporary_difference": IntRange(0, 1_000, 50, "一時差異"),
        "permanent_difference": IntRange(0, 500, 50, "永久差異"),
        "tax_rate_percent": IntRange(0, 50, 5, "仮の税率（%）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(16, "税務調整と税効果会計", "16-tax-and-deferred-tax"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
temporary_difference = 200   # 一時差異（損金に算入されない引当金など）
permanent_difference = 100   # 永久差異（損金に算入されない交際費など）
tax_rate_percent = 30        # 仮定した税率（%）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter02.income_statement import income_tax
from lib.chapter16.tax import deferred_tax, tax_expense, taxable_income

taxable = taxable_income(
    1_000, nondeductible_expenses=temporary_difference + permanent_difference
)
current = income_tax(taxable, tax_rate_percent)
closing = deferred_tax(temporary_difference, tax_rate_percent)
adjustment, total = tax_expense(current, 0, closing)
print(f"課税所得 {taxable:,}、当期の税金 {current:,}、調整額 {adjustment:,}")
print(f"税金費用 {total:,}（会計の利益 1,000 に対して {total / 1_000:.0%}）")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter16.plot import plot_tax_effect

display(plot_tax_effect(temporary_difference, permanent_difference, tax_rate_percent))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n一時差異と永久差異を別々に動かして、税金費用の変化をくらべます。"
        ),
        TAX_EFFECT.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、課税所得 1,300、当期の税金 390、調整額 -60、税金費用 330（33%）です
- 一時差異を 600 にしても、税金費用は 330 のままです
- 永久差異を 0 にすると、税金費用は利益に税率を掛けた 300 になります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (TAX_EFFECT,))
