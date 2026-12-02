"""税率（パーセント）の受け付け方が、章をまたいでそろっていることのテスト。

第 2 章の `income_tax` と第 10 章の `tax_amount` は、税率の範囲の検査を、それぞれ持つ
（意味が違うので、共通の部品にしていない。`outline.md` 判断 36）。
片方だけ直して、受け付ける範囲がずれたら失敗する。
"""

import pytest

from lib.chapter02.income_statement import income_tax
from lib.chapter10.appraisal import tax_amount


@pytest.mark.parametrize("rate", [0, 1, 99, 100])
def test_どちらも税率0から100のパーセントを受け付ける(rate: int) -> None:
    income_tax(1_000, rate)
    tax_amount(1_000, rate)


@pytest.mark.parametrize("rate", [-1, 101])
def test_どちらも範囲の外の税率を同じメッセージで断る(rate: int) -> None:
    with pytest.raises(ValueError) as from_income_tax:
        income_tax(1_000, rate)
    with pytest.raises(ValueError) as from_tax_amount:
        tax_amount(1_000, rate)
    assert str(from_income_tax.value) == str(from_tax_amount.value)
