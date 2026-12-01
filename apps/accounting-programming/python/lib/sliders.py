"""ノートブックで使うスライダー（ipywidgets）を作る。"""

from ipywidgets import IntSlider


def int_slider(
    value: int, *, minimum: int, maximum: int, step: int, label: str
) -> IntSlider:
    """整数（円など）のスライダーを返す。

    IntSlider は、範囲の外の初期値を黙って範囲に丸める。「Parameters」のセルに
    書いた値と違う値で動かないように、先に確かめてエラーにする。
    スライダーは、動かし終えたときに 1 回だけ再計算する。
    """
    if not minimum <= value <= maximum:
        raise ValueError(f"{label}は {minimum} 以上 {maximum} 以下にする: {value}")
    if (value - minimum) % step != 0:
        raise ValueError(f"{label}は {minimum} から {step} 刻みの値にする: {value}")
    return IntSlider(
        value=value,
        min=minimum,
        max=maximum,
        step=step,
        description=label,
        continuous_update=False,
        style={"description_width": "initial"},
    )
