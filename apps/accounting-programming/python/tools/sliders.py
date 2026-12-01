"""ノートブックのスライダーの仕様と、仕様からセルのコードを作る部品。

スライダーは、手で書かずに仕様（データ）として登録する。テスト
（test/sliders/）が、登録した全仕様の描画の関数を、直接呼んで確かめる。
"""

from collections.abc import Callable
from dataclasses import dataclass

from matplotlib.figure import Figure
from nbformat.notebooknode import NotebookNode

from tools.notebook_builder import code


@dataclass(frozen=True)
class IntRange:
    """整数のスライダー 1 本の範囲。"""

    minimum: int
    maximum: int
    step: int
    label: str


@dataclass(frozen=True)
class Interaction:
    """描画の関数と、引数ごとのスライダー。

    ranges のキーは、描画の関数の引数の名前であり、初期値を持つ
    「Parameters」のセルの変数の名前でもある。順番は、引数の順にする。
    """

    render: Callable[..., Figure]
    ranges: dict[str, IntRange]

    def source(self) -> str:
        """スライダーを表示するセルのコード。"""
        name = self.render.__name__
        sliders = "".join(
            f"    {argument}=int_slider(\n"
            f"        {argument},\n"
            f"        minimum={r.minimum:_},\n"
            f"        maximum={r.maximum:_},\n"
            f"        step={r.step:_},\n"
            f'        label="{r.label}",\n'
            f"    ),\n"
            for argument, r in self.ranges.items()
        )
        return (
            "from ipywidgets import interact\n\n"
            f"from {self.render.__module__} import {name}\n"
            "from lib.sliders import int_slider\n\n"
            f"_ = interact(\n    {name},\n{sliders})"
        )

    def cell(self) -> NotebookNode:
        return code(self.source())


@dataclass(frozen=True)
class NotebookSpec:
    """ノートブック 1 本の中身。interactions は、cells に含むスライダーの仕様。"""

    cells: Callable[[], list[NotebookNode]]
    interactions: tuple[Interaction, ...] = ()
