"""間接法の営業キャッシュ・フローの図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter11.cash_flow import load_company, operating_cf_indirect

_YEAR = "FY2"
_OTHER_ITEMS = ["interest_dividend_income", "interest_expense", "gain_on_sale"]


def plot_operating_cf(
    receivables_change: int, inventories_change: int, payables_change: int
) -> Figure:
    """第 2 期の利益と減価償却費のままで、3 つの残高の増減を変えた図を描く。"""
    base = operating_cf_indirect(load_company(), _YEAR)
    items = [
        int(base["pretax_profit"]),
        int(base["depreciation"]),
        int(base[_OTHER_ITEMS].sum()),
        -receivables_change,
        -inventories_change,
        payables_change,
    ]
    values = [*items, sum(items)]
    labels = [
        "Pretax\nprofit",
        "Depreciation",
        "Other",
        "Receivables",
        "Inventories",
        "Payables",
        "Subtotal",
    ]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    colors = ["tab:blue" if value >= 0 else "tab:red" for value in values[:-1]]
    ax.bar(labels, values, color=[*colors, "tab:gray"])
    ax.axhline(0, color="black", linewidth=0.8)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Thousand yen")
    ax.set_title("Operating cash flow (indirect method)")
    ax.tick_params(axis="x", labelsize="small")
    fig.tight_layout()
    plt.close(fig)
    return fig
