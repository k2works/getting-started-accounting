def net_assets(assets: int, liabilities: int) -> int:
    """純資産 = 資産 − 負債 を返す。負債が資産を超えると、マイナスになる。"""
    if assets < 0 or liabilities < 0:
        raise ValueError("資産と負債は 0 円以上でなければならない")
    return assets - liabilities


def is_balanced(assets: int, liabilities: int, equity: int) -> bool:
    """資産 = 負債 + 純資産（equity）が成り立つかを返す。"""
    return net_assets(assets, liabilities) == equity


def is_insolvent(assets: int, liabilities: int) -> bool:
    """債務超過（負債が資産を超え、純資産がマイナス）かを返す。"""
    return net_assets(assets, liabilities) < 0
