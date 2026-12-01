"""決算整理で使う計算。金額は円の整数で、1 円未満は切り捨てる（学習用の仮定）。"""


def straight_line_depreciation(
    cost: int, useful_life: int, residual_value: int = 0
) -> int:
    """定額法の 1 年分の減価償却費 = (取得原価 − 残存価額) ÷ 耐用年数。"""
    if useful_life <= 0:
        raise ValueError("耐用年数は 1 年以上でなければならない")
    if not 0 <= residual_value <= cost:
        raise ValueError("残存価額は 0 以上、取得原価以下でなければならない")
    return (cost - residual_value) // useful_life


def declining_balance_depreciation(
    cost: int, accumulated: int, rate_permille: int
) -> int:
    """定率法の 1 年分の減価償却費 = (取得原価 − 償却累計額) × 償却率。

    償却率は千分率（400 は 0.400）で指定する。税法の保証率などは扱わない。
    """
    return (cost - accumulated) * rate_permille // 1000


def straight_line_book_values(cost: int, years: int) -> list[int]:
    """定額法（残存価額 0）の帳簿価額を、取得時から years 年後まで並べる。"""
    expense = straight_line_depreciation(cost, years)
    return [cost - expense * year for year in range(years + 1)]


def declining_book_values(cost: int, rate_permille: int, years: int) -> list[int]:
    """定率法の帳簿価額を、取得時から years 年後まで並べる。"""
    values = [cost]
    for _ in range(years):
        accumulated = cost - values[-1]
        expense = declining_balance_depreciation(cost, accumulated, rate_permille)
        values.append(values[-1] - expense)
    return values


def doubtful_allowance(receivables: int, rate_percent: int) -> int:
    """貸倒引当金の必要額 = 債権の残高 × 設定率（パーセント）。"""
    return receivables * rate_percent // 100


def allowance_adjustment(required: int, current_balance: int) -> int:
    """引当金の調整額。プラスは繰り入れ、マイナスは戻し入れ。"""
    return required - current_balance


def months_portion(annual_amount: int, months: int) -> int:
    """1 年分の金額のうち、months か月分を返す（経過勘定の月割り）。"""
    if not 0 <= months <= 12:
        raise ValueError("月数は 0 以上 12 以下にする")
    return annual_amount * months // 12


def recoverable_amount(net_selling_price: int, value_in_use: int) -> int:
    """回収可能価額 = 正味売却価額と使用価値の、高い方。"""
    return max(net_selling_price, value_in_use)


def impairment_loss(
    book_value: int, undiscounted_cash_flows: int, recoverable: int
) -> int:
    """減損の兆候がある資産の減損損失を返す。

    割り引く前の将来キャッシュ・フローが帳簿価額を下回るときに認識し、
    帳簿価額を回収可能価額まで減らす。
    """
    if undiscounted_cash_flows >= book_value:
        return 0
    return max(book_value - recoverable, 0)
