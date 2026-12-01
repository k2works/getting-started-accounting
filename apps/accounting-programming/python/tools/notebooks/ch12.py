"""第 12 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter12.plot import plot_roe_decomposition
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, NotebookSpec

NAME = "ch12_pandas_plot_and_profitability"

ROE_PARTS = Interaction(
    plot_roe_decomposition,
    {
        "net_margin": FloatRange(0.0, 0.20, 0.01, "当期純利益率"),
        "asset_turnover": FloatRange(0.5, 3.0, 0.1, "総資本回転率"),
        "leverage": FloatRange(1.0, 5.0, 0.1, "財務レバレッジ"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(12, "pandas の図と収益性の分析", "12-profitability-and-growth"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
net_margin = 0.05       # 当期純利益率。0.00 から 0.20 まで、0.01 刻み
asset_turnover = 1.2    # 総資本回転率。0.5 から 3.0 まで、0.1 刻み
leverage = 2.2          # 財務レバレッジ。1.0 から 5.0 まで、0.1 刻み
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter11.cash_flow import load_company
from lib.chapter12.profitability import capital_returns, roe_decomposition

data = load_company()
display(capital_returns(data).round(4))
display(roe_decomposition(data).round(4))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter12.plot import plot_roe_decomposition

display(plot_roe_decomposition(net_margin, asset_turnover, leverage))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n3 つの要素のどれを変えると、ROE がどれだけ変わるかを確かめます。"
        ),
        ROE_PARTS.cell(),
        markdown(
            """
## 試してみよう

- 初期値（利益率 5%、回転率 1.2、レバレッジ 2.2）では、ROA は 6.0%、ROE は 13.2% です
- レバレッジだけを 4.4 にすると、ROA は変わらず、ROE は 2 倍の 26.4% になります
- 利益率を 0 にすると、回転率やレバレッジを上げても ROE は 0 のままです
"""
        ),
    ]


SPEC = NotebookSpec(cells, (ROE_PARTS,))
