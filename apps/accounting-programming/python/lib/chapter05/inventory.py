"""棚卸資産の期末の金額と、剰余金の配当に伴う準備金。金額は円の整数。"""

# 在庫の動き 1 件は、(種類 "in" か "out", 数量, 仕入れの単価)。払い出しの単価は 0
Move = tuple[str, int, int]


def check_move(kind: str, quantity: int, stock: int) -> None:
    """在庫の動きの種類と、払い出しの数量が在庫以下であることを確かめる。"""
    if kind not in ("in", "out"):
        raise ValueError(f"知らない種類の取引: {kind}")
    if kind == "out" and quantity > stock:
        raise ValueError(f"在庫が足りない: 在庫 {stock}、払い出し {quantity}")


def fifo_inventory(moves: list[Move]) -> int:
    """先入先出法の期末の在庫の金額を返す。"""
    lots: list[list[int]] = []  # [残りの数量, 単価] を、仕入れた順に並べる
    for kind, quantity, price in moves:
        check_move(kind, quantity, sum(lot[0] for lot in lots))
        if kind == "in":
            lots.append([quantity, price])
            continue
        while quantity > 0:
            used = min(quantity, lots[0][0])
            lots[0][0] -= used
            quantity -= used
            if lots[0][0] == 0:
                lots.pop(0)
    return sum(count * price for count, price in lots)


def moving_average_inventory(moves: list[Move]) -> int:
    """移動平均法の期末の在庫の金額を返す。払い出す金額の 1 円未満は切り捨てる。"""
    stock, value = 0, 0
    for kind, quantity, price in moves:
        check_move(kind, quantity, stock)
        if kind == "in":
            stock += quantity
            value += quantity * price
        elif quantity > 0:
            value -= value * quantity // stock
            stock -= quantity
    return value


def periodic_average_inventory(moves: list[Move]) -> int:
    """総平均法の期末の在庫の金額を返す。1 円未満は切り捨てる。"""
    stock, bought, total = 0, 0, 0
    for kind, quantity, price in moves:
        check_move(kind, quantity, stock)
        if kind == "in":
            stock += quantity
            bought += quantity
            total += quantity * price
        else:
            stock -= quantity
    if bought == 0:
        return 0
    return total * stock // bought


def cost_of_goods_sold(moves: list[Move], ending_inventory: int) -> int:
    """売上原価 = 仕入れの合計（期首の在庫を含む） − 期末の在庫。"""
    purchases = sum(qty * price for kind, qty, price in moves if kind == "in")
    return purchases - ending_inventory


def shrinkage_loss(book_quantity: int, actual_quantity: int, unit_cost: int) -> int:
    """棚卸減耗費 = (帳簿の数量 − 実地の数量) × 原価の単価。"""
    if actual_quantity > book_quantity:
        raise ValueError("実地の数量が帳簿より多い場合は扱わない")
    return (book_quantity - actual_quantity) * unit_cost


def valuation_loss(unit_cost: int, net_selling_price: int, quantity: int) -> int:
    """商品評価損 = (原価 − 正味売却価額) × 実地の数量。値上がりは 0。"""
    return max(unit_cost - net_selling_price, 0) * quantity


def reserve_shortfall(capital: int, reserves: int) -> int:
    """準備金が、資本金の 4 分の 1 に達するまでの不足額を返す。"""
    return max(capital // 4 - reserves, 0)


def legal_reserve_amount(dividend: int, capital: int, reserves: int) -> int:
    """剰余金の配当のときに、準備金に積み立てる額を返す。

    reserves は資本準備金と利益準備金の合計。配当の 10 分の 1 と、
    資本金の 4 分の 1 までの不足額の、小さい方を積み立てる。
    """
    return min(dividend // 10, reserve_shortfall(capital, reserves))
