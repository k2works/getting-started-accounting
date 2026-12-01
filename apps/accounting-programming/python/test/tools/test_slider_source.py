"""スライダーの仕様から作るセルのコードのテスト。"""

from lib.chapter08.plot import plot_portfolio
from tools.sliders import FloatRange, Interaction, IntRange


def test_範囲の型に合わせてスライダーの作り方を選ぶ() -> None:
    source = Interaction(
        plot_portfolio,
        {
            "corr": FloatRange(-1.0, 1.0, 0.1, "相関係数"),
            "weight_a": IntRange(0, 100, 10, "比率"),
        },
    ).source()
    assert "from lib.sliders import float_slider, int_slider\n" in source
    assert "    corr=float_slider(\n" in source
    assert "        minimum=-1.0,\n" in source
    assert "        step=0.1,\n" in source
    assert "    weight_a=int_slider(\n" in source


def test_使う作り方だけを読み込む() -> None:
    only_float = Interaction(
        plot_portfolio, {"corr": FloatRange(-1.0, 1.0, 0.1, "相関係数")}
    ).source()
    assert "from lib.sliders import float_slider\n" in only_float
