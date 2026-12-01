"""第 3 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter03.plot import plot_trial_balance
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch03_containers_and_journal"

TRIAL_BALANCE = Interaction(
    plot_trial_balance,
    {
        "purchase": IntRange(100_000, 2_000_000, 50_000, "仕入"),
        "sale": IntRange(100_000, 2_000_000, 50_000, "売上"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(3, "仕訳と試算表", "03-containers-and-journal"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
purchase = 300_000   # 掛けで仕入れた金額（円）
sale = 450_000       # 掛けで売った金額（円）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter03.journal import post_entries, trial_balance

balances = post_entries(
    [
        ("現金", "資本金", 500_000),
        ("仕入", "買掛金", purchase),
        ("売掛金", "売上", sale),
    ]
)
for account, balance in balances.items():
    side = "借方" if balance > 0 else "貸方"
    print(f"{account}: {side} {abs(balance):,} 円")
debit, credit = trial_balance(balances)
print(f"借方の合計 {debit:,} 円、貸方の合計 {credit:,} 円")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter03.plot import plot_trial_balance

display(plot_trial_balance(purchase, sale))
"""
        ),
        markdown("## スライダーで動かす\n\n仕入と売上の金額を動かします。"),
        TRIAL_BALANCE.cell(),
        markdown(
            """
## 試してみよう

- 初期値では、借方の合計も貸方の合計も 1,250,000 円です
- どちらのつまみを動かしても、左右の列の高さは同じです。1 つの仕訳が、借方と貸方に同じ金額を足すからです
"""
        ),
    ]


SPEC = NotebookSpec(cells, (TRIAL_BALANCE,))
