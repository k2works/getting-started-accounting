---
type: Article
title: "第 16 章: 税務調整と税効果会計"
description: "会計の利益から課税所得を求める税務調整と、一時差異に対する繰延税金資産・負債、法人税等調整額を計算する。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 16 章: 税務調整と税効果会計

## 16.1 この章の地図

税金は、会計の利益にそのまま税率を掛けた額ではありません。税法の**所得**を求める調整と、会計と税務の「時期のずれ」を財務諸表で合わせる**税効果会計**を学びます。

![税効果会計](images/ch16-tax-effect.png)

図の読み方です。左から、当期の税金（Current tax）、法人税等調整額（Deferred adjustment）、損益計算書の税金費用（Tax expense）、会計の利益に税率を掛けた額（Profit x rate）です。調整額はマイナスになることがあります。図は、仮の値の例です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 課税所得、税務調整、一時差異と永久差異、繰延税金資産・負債、法人税等調整額 |
| 新しく使う Python | なし（引数のデフォルト値の復習） |
| ファイル | `lib/chapter16/tax.py`、`lib/chapter16/plot.py`、`test/chapter16/` |
| 前提 | [第 2 章](02-data-types-and-variables.md) の `income_tax`、[第 10 章](10-scipy-and-investment-appraisal.md) の `tax_amount` |

| 言葉 | コードの名前 |
| :--- | :--- |
| 課税所得 | `taxable_income` |
| 繰延税金資産・負債 | `deferred_tax`（プラスは資産、マイナスは負債） |
| 法人税等調整額と税金費用 | `tax_expense` |

## 16.2 予想する

会計の利益は 1,000 です。次の 2 つの費用は、税務では**当期の損金にできません**。税率は、**仮に** 30% とします。

- 貸倒引当金の繰入 200。後の年に、損金にできます
- 交際費のうち 100。後の年になっても、損金にできません

1. 当期の税金は、いくらですか
2. 税効果会計を使うと、損益計算書の税金費用は、いくらになりますか
3. 2 の税金費用は、会計の利益の何 % ですか。30% になるでしょうか

## 16.3 税務と税効果の考え方

!!! warning "この章の税金は、学習用の簡略化です"
    税率は、仮の値です。実際の税金は、法人税のほかに地方税などがあり、計算の方法も定められています。2026 年 4 月 1 日以後に開始する事業年度からは、防衛特別法人税も加わります（[国税庁の案内](https://www.nta.go.jp/taxes/nozei/bouei_noufu/index.htm)、2026-12-01 に確認）。この記事では、実際の税率の数値は扱いません。申告や会計処理の判断には、使わないでください。

### 課税所得

法人税法は、所得の金額を、**益金の額から損金の額を引いた額**と定めています（第 22 条第 1 項。2026-12-01 に e-Gov 法令検索で確認）。会計の収益と費用は、益金と損金に一致するとは限らないので、会計の利益に調整を加えて、課税所得を求めます。

| 調整 | 意味 | 会計の利益に |
| :--- | :--- | :--- |
| 損金不算入 | 会計では費用だが、税務では損金にしない | 足す |
| 益金算入 | 会計では収益でないが、税務では益金にする | 足す |
| 損金算入 | 会計では費用でないが、税務では損金にする | 引く |
| 益金不算入 | 会計では収益だが、税務では益金にしない | 引く |

税額は、課税所得に税率を掛けて求めます。法人税は、会社が自分で計算して申告し、納めます。

### 税効果会計

**税効果会計**は、会計上の資産・負債の金額と、課税所得の計算上の金額との差異がある場合に、法人税等の金額を適切に期間に配分して、税引前の当期純利益と法人税等を対応させる会計処理です（財務諸表等規則 第 8 条の 11 の考え方。2026-12-01 に確認）。

| 差異 | 意味 | 税効果の対象 |
| :--- | :--- | :--- |
| 一時差異 | 後の期に解消する（時期のずれ） | 対象 |
| 永久差異 | 解消しない | 対象外 |

- **繰延税金資産**: 将来の税金を減らす一時差異（将来減算一時差異）に対する、税金の前払いにあたる金額
- **繰延税金負債**: 将来の税金を増やす一時差異（将来加算一時差異）に対する、税金の後払いにあたる金額
- **法人税等調整額**: 繰延税金資産・負債の増減を、損益計算書に反映する金額
- 繰延税金資産は、**将来の課税所得があって、税金を減らせると見込める場合**にだけ計上します（**回収可能性**）。この章の関数は、回収できることを前提にします

一時差異の定義や回収可能性の判断の基準は、企業会計基準委員会などの基準に定められています。この章は考え方の紹介で、基準の原文は確認していません。

## 16.4 プログラミング

### Red と Green: 課税所得

`practice/chapter16/` を作り、`test_tax.py` を書きます。4 つの調整は、ない場合が多いので、**デフォルト値を 0** にした引数にします。

<!-- replay: imports practice/chapter16/test_tax.py -->
```python
import pytest

from practice.chapter16.tax import taxable_income
```

<!-- replay: add practice/chapter16/test_tax.py -->
```python
def test_課税所得は会計の利益に4つの調整をする() -> None:
    assert (
        taxable_income(
            accounting_profit=1_000,
            nondeductible_expenses=300,
            taxable_only_revenue=40,
            deductible_only_expenses=50,
            nontaxable_revenue=20,
        )
        == 1_270
    )


def test_調整がなければ会計の利益のまま() -> None:
    assert taxable_income(1_000) == 1_000


def test_調整の金額は0以上で指定する() -> None:
    with pytest.raises(ValueError, match="調整"):
        taxable_income(1_000, nontaxable_revenue=-1)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter16.tax'
```

調整の向きは、引数の名前で決まります。金額にマイナスを入れて向きを変えることは、認めません。

<!-- replay: add practice/chapter16/tax.py -->
```python
def taxable_income(
    accounting_profit: int,
    nondeductible_expenses: int = 0,
    taxable_only_revenue: int = 0,
    deductible_only_expenses: int = 0,
    nontaxable_revenue: int = 0,
) -> int:
    """会計の利益に、4 つの調整をして課税所得を求める。

    損金不算入と益金算入は足し、損金算入と益金不算入は引く。
    """
    additions = (nondeductible_expenses, taxable_only_revenue)
    deductions = (deductible_only_expenses, nontaxable_revenue)
    if min(*additions, *deductions) < 0:
        raise ValueError("調整の金額は 0 以上で指定する")
    return accounting_profit + sum(additions) - sum(deductions)
```

<!-- replay: run -->
```text
3 passed
```

### 繰延税金

税率を掛けて切り捨てる計算は、第 10 章の `tax_amount` を使います。`tax_amount` は、マイナスの値でも 0 の方向に切り捨てます。`//` をそのまま使うと、マイナスの値は小さい方（絶対値の大きい方）に丸まるためです。

```text
>>> 199 * 30 // 100, -199 * 30 // 100
(59, -60)
```

<!-- replay: imports practice/chapter16/test_tax.py -->
```python
import pytest

from practice.chapter16.tax import deferred_tax, taxable_income
```

<!-- replay: add practice/chapter16/test_tax.py -->
```python
@pytest.mark.parametrize(("difference", "expected"), [(200, 60), (-200, -60), (0, 0)])
def test_繰延税金は一時差異に税率を掛ける(difference: int, expected: int) -> None:
    assert deferred_tax(difference, tax_rate_percent=30) == expected


@pytest.mark.parametrize("difference", [199, -199])
def test_繰延税金の端数は金額の小さい側に切り捨てる(difference: int) -> None:
    assert abs(deferred_tax(difference, 30)) == 59
```

<!-- replay: imports practice/chapter16/tax.py -->
```python
from lib.chapter10.appraisal import tax_amount
```

<!-- replay: add practice/chapter16/tax.py -->
```python
def deferred_tax(temporary_difference: int, tax_rate_percent: int) -> int:
    """一時差異に税率を掛ける。プラスは繰延税金資産、マイナスは繰延税金負債。

    1 円未満は、金額の小さい側に切り捨てる。
    """
    return tax_amount(temporary_difference, tax_rate_percent)
```

<!-- replay: run -->
```text
8 passed
```

### 法人税等調整額と税金費用

繰延税金資産が**増える**と、税金費用は**減ります**。そのため、調整額は「期首の残高 − 期末の残高」です。最後のテストは、税効果会計の後に残る税負担のずれが、永久差異の分だけであることを確かめます。

<!-- replay: imports practice/chapter16/test_tax.py -->
```python
import pytest

from lib.chapter02.income_statement import income_tax
from practice.chapter16.tax import deferred_tax, tax_expense, taxable_income
```

<!-- replay: add practice/chapter16/test_tax.py -->
```python
def test_繰延税金資産が増えれば法人税等調整額はマイナス() -> None:
    assert tax_expense(current_tax=390, opening_deferred=0, closing_deferred=60) == (
        -60,
        330,
    )


def test_繰延税金資産が取り崩されれば法人税等調整額はプラス() -> None:
    assert tax_expense(current_tax=240, opening_deferred=60, closing_deferred=0) == (
        60,
        300,
    )


def test_税効果会計の後に残る税負担のずれは永久差異の分() -> None:
    # 会計の利益 1,000。引当金 200 は一時差異、交際費 100 は永久差異
    current = income_tax(taxable_income(1_000, nondeductible_expenses=300), 30)
    _, total = tax_expense(current, 0, deferred_tax(200, 30))
    assert current == 390
    assert total == (1_000 + 100) * 30 // 100
```

<!-- replay: add practice/chapter16/tax.py -->
```python
def tax_expense(
    current_tax: int, opening_deferred: int, closing_deferred: int
) -> tuple[int, int]:
    """(法人税等調整額, 税金費用の合計) を返す。

    deferred は、繰延税金資産から繰延税金負債を引いた残高。
    """
    adjustment = opening_deferred - closing_deferred
    return adjustment, current_tax + adjustment
```

<!-- replay: run -->
```text
11 passed
```

### Refactor

税金の掛け算は、第 2 章と第 10 章の関数を使い、新しく書いていません。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter16
```

```text
13 passed
```

### 予想の答え合わせ

`practice/chapter16/answer.py` に保存して、`uv run python -m practice.chapter16.answer` で実行します。

```python
from lib.chapter02.income_statement import income_tax
from lib.chapter16.tax import deferred_tax, tax_expense, taxable_income

current = income_tax(taxable_income(1_000, nondeductible_expenses=200 + 100), 30)
adjustment, total = tax_expense(current, 0, deferred_tax(200, 30))
print(current, adjustment, total, f"{total / 1_000:.0%}")
```

```text
390 -60 330 33%
```

- 1 つ目の問い: 課税所得 1,300 に 30% を掛けた、390 です
- 2 つ目の問い: 一時差異 200 の繰延税金資産 60 を計上し、税金費用は 330 になります
- 3 つ目の問い: 33% で、30% にはなりません。**永久差異の交際費 100 の分（30）は、後の年にも解消しない**からです

### ノートブックで試す

`notebooks/ch16_tax_and_deferred_tax.ipynb` を開き、一時差異・永久差異・仮の税率をスライダーで動かします。一時差異だけを変えても、税金費用が変わらないことを確かめます。

## 16.5 規則で言うと

1. **会計の利益と課税所得は、別の数**
2. **一時差異は税効果で調整し、永久差異は残る**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 当期の税金と税金費用 | 税金費用は、法人税等調整額を加減した損益計算書の金額です |
| 繰延税金資産と前払金 | 繰延税金資産は、将来の税金を減らせる見込みです |
| 法定の税率と実際の負担 | 永久差異などで、利益に対する税金の割合は税率と一致しないことがあります |

**プログラミングの注意**: 税率を掛けて 1 円未満を切り捨てる計算は、マイナスの数で確かめます。繰延税金負債のように、金額がマイナスになる場合でも、0 の方向に切り捨てます（第 10 章の `tax_amount`）。

**このモデルが成り立たない場面**: 将来の税率が変わると、繰延税金の金額も変わります。回収できる見込みがない繰延税金資産は、計上できません。欠損金の繰越し、税額控除、地方税の計算、連結の税効果は扱っていません。

## 16.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 税務調整の 4 つの名前と、足すか引くかを書いてください |
| 生成 | 税引前の利益に対する税金費用の割合（税負担率）を返す関数 `effective_tax_ratio` を、テストから書いてください。利益が 0 以下なら `ValueError` にします |
| 多様 | 前の期に計上した一時差異 200 が、この期に解消しました（仮の税率 30%、会計の利益 1,000、ほかの差異なし）。当期の税金と税金費用を、手で計算してから確かめてください |
| 交互 | 第 11 章の共通データ（FY2）の復習です。税引前当期純利益は 9,400、当期純利益は 6,700 でした。差の税金費用から、税負担率はおよそ何 % ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 16.3 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def effective_tax_ratio(profit: int, expense: int) -> float:
        if profit <= 0:
            raise ValueError("利益は 1 以上にする")
        return expense / profit


    def test_税負担率は税金費用を利益で割る() -> None:
        assert effective_tax_ratio(1_000, 330) == pytest.approx(0.33)
        with pytest.raises(ValueError):
            effective_tax_ratio(0, 0)
    ```

    **多様**: 前の期に、会計では費用にして、税務では損金にしなかった 200 です（16.2 の貸倒引当金と同じ形）。この期に解消すると、会計では、もう費用になりません。しかし、税務では**この期の損金になる**ので、損金算入として 200 を引きます。課税所得は 1,000 − 200 = 800、当期の税金は 240 です。繰延税金資産 60 を取り崩すので、税金費用は 240 + 60 = 300 になります。

    ```python
    def test_多様の解答() -> None:
        taxable = taxable_income(1_000, deductible_only_expenses=200)
        current = income_tax(taxable, 30)
        assert tax_expense(current, deferred_tax(200, 30), 0) == (60, 300)
    ```

    **交互**: 税金費用は 9,400 − 6,700 = 2,700 です。2,700 ÷ 9,400 ≒ 28.7% です。

    ```python
    def test_交互の解答() -> None:
        assert 2_700 / 9_400 == pytest.approx(0.287, abs=0.001)
    ```

## 16.7 振り返り

- 税効果会計をしないと、2 年間の損益計算書の税金は、どう見えますか
- 永久差異の例を、自分の言葉で説明してください

## 16.8 まとめ

- 会計の利益を税務調整して、課税所得を求めた
- 一時差異に繰延税金を計上し、税引前の利益と税金費用を対応させた

[第 17 章](17-consolidation-and-goodwill.md) では、会社の合併と、グループの決算をまとめる連結会計を学びます。
