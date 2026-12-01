"""のれんと、取得した日の連結貸借対照表の学習用の簡略な計算。

子会社の資産と負債は時価に直した後の金額とし、内部取引、税効果、取得した後の
利益の変動は扱わない。
"""

import pandas as pd

ASSET_ACCOUNTS = ("cash", "other_assets", "investment_in_subsidiary", "goodwill")
_MAX_AMORTIZATION_YEARS = 20


def check_ownership(ownership_percent: int) -> None:
    """持分の割合が 1% から 100% であることを確かめる。"""
    if not 1 <= ownership_percent <= 100:
        raise ValueError("持分の割合は 1 以上 100 以下のパーセントにする")


def non_controlling_interest(fair_net_assets: int, ownership_percent: int) -> int:
    """非支配株主持分 = 子会社の時価の純資産のうち、親会社の持分でない部分。"""
    check_ownership(ownership_percent)
    return fair_net_assets - fair_net_assets * ownership_percent // 100


def goodwill(
    acquisition_cost: int, fair_net_assets: int, ownership_percent: int = 100
) -> int:
    """のれん = 取得原価 − 親会社の持分の時価の純資産。マイナスは負ののれん。"""
    others = non_controlling_interest(fair_net_assets, ownership_percent)
    return acquisition_cost - (fair_net_assets - others)


def goodwill_amortization(amount: int, years: int) -> int:
    """定額法の 1 年分の償却額。償却の期間は 20 年以内。"""
    if not 1 <= years <= _MAX_AMORTIZATION_YEARS:
        raise ValueError("償却の期間は 1 年以上 20 年以内にする")
    if amount < 0:
        raise ValueError("負ののれんは償却せず、利益にする")
    return amount // years


def is_controlled(voting_percent: int, has_additional_condition: bool) -> bool:
    """他の会社の意思決定機関を支配しているとみなすか（簡略版）。

    議決権の過半数、または 40% 以上 50% 以下で追加の要件を満たす場合。
    """
    if voting_percent > 50:
        return True
    return voting_percent >= 40 and has_additional_condition


def combine(parent: pd.DataFrame, subsidiary: pd.DataFrame) -> pd.Series:
    """科目（account）と金額（amount）の 2 つの表を、科目で結合して合算する。"""
    merged = pd.merge(
        parent, subsidiary, on="account", how="outer", suffixes=("_p", "_s")
    ).set_index("account")
    return merged.fillna(0).sum(axis=1).astype("int64")


def consolidate(
    parent: pd.DataFrame, subsidiary: pd.DataFrame, ownership_percent: int
) -> pd.Series:
    """取得した日の連結貸借対照表の残高を返す。

    親会社の表の investment_in_subsidiary が、子会社の株式の取得原価。
    """
    own = parent.set_index("account")["amount"]
    sub = subsidiary.set_index("account")["amount"]
    net_assets = int(sub["capital"] + sub["retained_earnings"])
    difference = goodwill(
        int(own["investment_in_subsidiary"]), net_assets, ownership_percent
    )
    result = combine(parent, subsidiary)
    # 投資と、子会社の純資産を相殺して消去する
    result = result.drop("investment_in_subsidiary")
    result["capital"] -= sub["capital"]
    result["retained_earnings"] -= sub["retained_earnings"]
    result["goodwill"] = max(difference, 0)
    result["retained_earnings"] += max(-difference, 0)
    result["non_controlling_interest"] = non_controlling_interest(
        net_assets, ownership_percent
    )
    return result


def totals(balances: pd.Series) -> tuple[int, int]:
    """(資産の合計, 負債と純資産の合計) を返す。"""
    is_asset = balances.index.isin(ASSET_ACCOUNTS)
    return int(balances[is_asset].sum()), int(balances[~is_asset].sum())
