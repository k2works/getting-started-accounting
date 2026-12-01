"""標準原価の差異分析。差異は「実際 − 標準」で、プラスが不利、マイナスが有利。"""


def _price_quantity(
    standard_price: int, standard_quantity: int, actual_price: int, actual_quantity: int
) -> tuple[int, int]:
    """価格の差の分と、数量の差の分。両方の差が重なる部分は、価格の側に含める。"""
    price_part = (actual_price - standard_price) * actual_quantity
    quantity_part = (actual_quantity - standard_quantity) * standard_price
    return price_part, quantity_part


def material_variances(
    standard_price: int, standard_quantity: int, actual_price: int, actual_quantity: int
) -> dict[str, int]:
    """直接材料費の価格差異と数量差異。standard_quantity は実際の生産量に対する量。"""
    price, quantity = _price_quantity(
        standard_price, standard_quantity, actual_price, actual_quantity
    )
    return {"price": price, "quantity": quantity, "total": price + quantity}


def labor_variances(
    standard_rate: int, standard_hours: int, actual_rate: int, actual_hours: int
) -> dict[str, int]:
    """直接労務費の賃率差異と作業時間差異。"""
    rate, efficiency = _price_quantity(
        standard_rate, standard_hours, actual_rate, actual_hours
    )
    return {"rate": rate, "efficiency": efficiency, "total": rate + efficiency}


def overhead_variances(
    actual_overhead: int,
    variable_rate: int,
    fixed_budget: int,
    normal_hours: int,
    actual_hours: int,
    standard_hours: int,
) -> dict[str, int]:
    """製造間接費の予算差異・能率差異・操業度差異。

    能率差異に、変動費と固定費の両方を含める方法とする。
    """
    if normal_hours <= 0 or fixed_budget % normal_hours != 0:
        raise ValueError("固定費予算は、基準操業度（1 以上）で割り切れる額にする")
    fixed_rate = fixed_budget // normal_hours
    standard_rate = variable_rate + fixed_rate
    budget = actual_overhead - (variable_rate * actual_hours + fixed_budget)
    efficiency = (actual_hours - standard_hours) * standard_rate
    capacity = (normal_hours - actual_hours) * fixed_rate
    return {
        "budget": budget,
        "efficiency": efficiency,
        "capacity": capacity,
        "total": actual_overhead - standard_hours * standard_rate,
    }


def variance_label(amount: int) -> str:
    """原価の差異の呼び方を返す。"""
    if amount > 0:
        return "不利差異"
    if amount < 0:
        return "有利差異"
    return "差異なし"
