"""第 5 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter05.plot import plot_legal_reserve
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch05_control_flow_and_inventory"

LEGAL_RESERVE = Interaction(
    plot_legal_reserve,
    {
        "dividend": IntRange(0, 3_000_000, 100_000, "配当"),
        "capital": IntRange(0, 40_000_000, 1_000_000, "資本金"),
        "reserves": IntRange(0, 10_000_000, 50_000, "準備金"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(5, "制御フローと棚卸資産", "05-control-flow-and-inventory"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
dividend = 1_000_000    # 剰余金の配当（円）
capital = 10_000_000    # 資本金（円）
reserves = 0            # 資本準備金と利益準備金の合計（円）
""",
            parameters=True,
        ),
        markdown("## 計算する"),
        code(
            """
from lib.chapter05.inventory import (
    fifo_inventory,
    legal_reserve_amount,
    moving_average_inventory,
    periodic_average_inventory,
)

moves = [("in", 10, 100), ("in", 10, 130), ("out", 15, 0), ("in", 5, 160)]
print(f"先入先出法: {fifo_inventory(moves):,} 円")
print(f"移動平均法: {moving_average_inventory(moves):,} 円")
print(f"総平均法:   {periodic_average_inventory(moves):,} 円")
print(f"準備金の積立額: {legal_reserve_amount(dividend, capital, reserves):,} 円")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter05.plot import plot_legal_reserve

display(plot_legal_reserve(dividend, capital, reserves))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n配当、資本金、準備金を動かして、積立額がどちらで決まるかを確かめます。"
        ),
        LEGAL_RESERVE.cell(),
        markdown(
            """
## 試してみよう

- 同じ取引でも、期末の在庫は、先入先出法 1,450 円、移動平均法 1,375 円、総平均法 1,240 円です
- 初期値では、積立額は配当の 10 分の 1 の 100,000 円です
- `reserves` のつまみを 2,450,000 円にすると、不足額の 50,000 円だけを積み立てます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (LEGAL_RESERVE,))
