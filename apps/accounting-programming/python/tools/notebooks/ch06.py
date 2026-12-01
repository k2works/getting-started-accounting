"""第 6 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import NotebookSpec

NAME = "ch06_modules_and_statements"


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(6, "一巡して財務諸表を作る", "06-modules-and-statements"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
sale = 900_000        # 掛けで売った金額（円）
purchase = 600_000    # 掛けで仕入れた金額（円）
dividend = 30_000     # 配当（円）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter06.statements import JournalEntry, build_statements

opening = [JournalEntry("現金", "資本金", 1_000_000)]
period = [
    JournalEntry("仕入", "買掛金", purchase),
    JournalEntry("売掛金", "売上", sale),
    JournalEntry("繰越利益剰余金", "現金", dividend),
]
s = build_statements(opening, period)
print(f"損益計算書: 売上高 {s.sales:,}、利益 {s.profit:,}")
print(f"株主資本等変動計算書: 期首 {s.opening_net_assets:,} → 期末 {s.net_assets:,}")
print(f"貸借対照表の資産: {s.assets:,}")
print(f"負債 {s.liabilities:,} + 純資産 {s.net_assets:,}")
"""
        ),
        markdown(
            """
## 試してみよう

- 初期値では、利益は 300,000 円、期末の純資産は 1,270,000 円です
- 配当だけを増やすと、利益は変わらず、期末の純資産が減ります
- この例では期末の商品を 0 としています。仕入れた分が、すべて売上原価になります
"""
        ),
    ]


SPEC = NotebookSpec(cells)
