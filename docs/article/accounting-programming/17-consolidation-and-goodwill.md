---
type: Article
title: "第 17 章: 合併ののれんと連結会計"
description: "のれんと非支配株主持分を計算し、pandas の merge で親会社と子会社の貸借対照表を合算して、投資と純資産を相殺消去する。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 17 章: 合併ののれんと連結会計

## 17.1 この章の地図

ほかの会社を取得すると、支払った金額と、受け取った純資産の差が生まれます。そして、親会社と子会社を 1 つの会社のように見る**連結財務諸表**を作ります。第 4 部の締めくくりです。

![のれんと非支配株主持分](images/ch17-goodwill.png)

図の読み方です。左から、親会社の持分にあたる純資産（Parent share）、のれん（Goodwill）、非支配株主持分（Non-controlling interest）です。子会社の時価の純資産は 700 です。取得原価が低いと、のれんは 0 より下（負ののれん）になります。図は、仮の値の例です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | のれんと償却、負ののれん、連結の範囲、投資と資本の相殺消去、非支配株主持分 |
| 新しく使う Python | pandas の `merge`（表の結合） |
| ファイル | `lib/chapter17/consolidation.py`、`lib/chapter17/plot.py`、`test/chapter17/` |
| 前提 | [第 16 章](16-tax-and-deferred-tax.md) まで。第 4 部 |

| 言葉 | コードの名前 |
| :--- | :--- |
| のれん、のれんの償却額 | `goodwill`、`goodwill_amortization` |
| 非支配株主持分 | `non_controlling_interest` |
| 支配の判定（簡略版） | `is_controlled` |
| 合算と連結 | `combine`、`consolidate`、`totals` |

## 17.2 予想する

親会社が、子会社の株式の 80% を 700 で取得しました。子会社の資産と負債を時価に直した後の純資産は、700 です。

1. のれんは、いくらですか
2. 親会社のものでない部分（非支配株主持分）は、いくらですか
3. 議決権の 45% だけを持っていても、子会社になることがあるでしょうか

## 17.3 結合と連結の考え方

### のれん

合併などで会社を取得するときは、受け入れる資産と負債を**時価**で評価します。取得原価が、受け入れた純資産を上回る分が**のれん**です。下回る分は**負ののれん**です。企業会計基準第 21 号「企業結合に関する会計基準」では、次のように定めています。

- のれんは資産に計上し、**20 年以内のその効果の及ぶ期間**にわたって、定額法その他の合理的な方法で規則的に償却する（第 32 項。重要性が乏しい場合の例外があります）
- 負ののれんが生じると見込まれる場合は、資産と負債の把握と配分を見直し、それでも下回る分は、その期の利益にする（第 33 項）

のれんの償却の考え方については、企業会計基準委員会が、2026 年 10 月から実務上の課題を検討しています。2026-11-17 時点の[委員会の公開ページ](https://www.asb-j.jp/jp/project/project_list/pj-20260903.html)では、第 32 項を変える決定は確認できませんでした。条項は 2026-12-01 に確認しました。最新の状況は、公式の情報を確認してください。

この章の償却は、定額法だけを扱います。

### 連結の範囲

**連結財務諸表**は、グループ全体を 1 つの会社のように表す財務諸表です。どの会社を含めるかは、持っている株式の割合だけでなく、**意思決定の機関を支配しているか**で判断します（支配力基準）。財務諸表等規則 第 8 条は、次のような場合を挙げています。

| 場合 | 支配しているとみなす |
| :--- | :--- |
| 議決権の過半数を持つ | はい |
| 40% 以上 50% 以下で、緊密な関係の者と合わせて過半数、役員などが取締役会の過半数、重要な方針を支配する契約、資金調達の過半を融資、などのいずれかに当てはまる | はい |
| 子会社を通じて支配する（間接の支配） | はい（その会社も子会社とみなす） |

このほかの要件や例外もあります（たとえば、支配していないことが明らかな場合は除きます）。この章の関数は、40% 未満の場合の要件を扱わない簡略版です。条文は 2026-12-01 に e-Gov 法令検索で確認しました。

支配まではしていないが、方針の決定に**重要な影響**を与えられる会社は**関連会社**と呼び、通常、**持分法**で処理します（この章では扱いません）。

### 連結の手順（取得した日）

1. 子会社の資産と負債を、時価に直す
2. 親会社と子会社の貸借対照表を、科目ごとに**合算**する
3. 親会社の**投資（子会社の株式）**と、子会社の**純資産**を**相殺して消去**する
4. 差額を、のれん（または負ののれん）にする
5. 子会社の純資産のうち、親会社の持分でない部分を、**非支配株主持分**にする

実際の連結では、グループの中の取引と、まだ実現していない利益も消去します。この章では扱いません。

## 17.4 プログラミング

### Red と Green: のれんと非支配株主持分

`practice/chapter17/` を作り、`test_consolidation.py` を書きます。非支配株主持分を先に求め、**のれん = 取得原価 −（時価の純資産 − 非支配株主持分）**とすると、切り捨ての端数が、どちらかの側にだけ残らず、連結後の貸借が必ず一致します。

<!-- replay: imports practice/chapter17/test_consolidation.py -->
```python
import pytest

from practice.chapter17.consolidation import goodwill, non_controlling_interest
```

<!-- replay: add practice/chapter17/test_consolidation.py -->
```python
def test_のれんは取得原価から持分の時価純資産を引く() -> None:
    assert goodwill(acquisition_cost=700, fair_net_assets=700) == 0
    assert goodwill(700, 700, ownership_percent=80) == 140


def test_取得原価が持分より小さければ負ののれん() -> None:
    assert goodwill(500, 700, 80) == -60


@pytest.mark.parametrize(("percent", "expected"), [(80, 140), (100, 0), (51, 343)])
def test_非支配株主持分は時価純資産のうち親会社でない分(
    percent: int, expected: int
) -> None:
    assert non_controlling_interest(700, percent) == expected


@pytest.mark.parametrize("percent", [0, 101])
def test_持分の割合が範囲の外なら受け付けない(percent: int) -> None:
    with pytest.raises(ValueError, match="持分"):
        non_controlling_interest(700, percent)
    with pytest.raises(ValueError, match="持分"):
        goodwill(700, 700, percent)


def test_持分1パーセントは受け付ける() -> None:
    assert non_controlling_interest(700, 1) == 693
    # 親会社の持分の 1 円未満は切り捨てる（999 の 80% は 799）
    others = non_controlling_interest(999, 80)
    assert others == 200
    assert isinstance(others, int)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter17.consolidation'
```

<!-- replay: add practice/chapter17/consolidation.py -->
```python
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
```

<!-- replay: run -->
```text
8 passed
```

### のれんの償却

<!-- replay: imports practice/chapter17/test_consolidation.py -->
```python
import pytest

from practice.chapter17.consolidation import (
    goodwill,
    goodwill_amortization,
    non_controlling_interest,
)
```

<!-- replay: add practice/chapter17/test_consolidation.py -->
```python
def test_のれんの償却は20年以内で定額() -> None:
    assert goodwill_amortization(140, years=20) == 7
    assert goodwill_amortization(140, years=1) == 140
    assert goodwill_amortization(100, years=3) == 33


@pytest.mark.parametrize("years", [0, 21])
def test_償却の年数が範囲の外なら受け付けない(years: int) -> None:
    with pytest.raises(ValueError, match="20 年"):
        goodwill_amortization(140, years)


def test_負ののれんは償却しない() -> None:
    with pytest.raises(ValueError, match="負ののれん"):
        goodwill_amortization(-1, 5)
    assert goodwill_amortization(0, 5) == 0
```

<!-- replay: add practice/chapter17/consolidation.py -->
```python
_MAX_AMORTIZATION_YEARS = 20


def goodwill_amortization(amount: int, years: int) -> int:
    """定額法の 1 年分の償却額。償却の期間は 20 年以内。"""
    if not 1 <= years <= _MAX_AMORTIZATION_YEARS:
        raise ValueError("償却の期間は 1 年以上 20 年以内にする")
    if amount < 0:
        raise ValueError("負ののれんは償却せず、利益にする")
    return amount // years
```

<!-- replay: run -->
```text
12 passed
```

### 支配の判定

境界の 40% と 50% は、**以上か、超えるか**を、テストで確かめます。

<!-- replay: imports practice/chapter17/test_consolidation.py -->
```python
import pytest

from practice.chapter17.consolidation import (
    goodwill,
    goodwill_amortization,
    is_controlled,
    non_controlling_interest,
)
```

<!-- replay: add practice/chapter17/test_consolidation.py -->
```python
@pytest.mark.parametrize(
    ("voting", "condition", "expected"),
    [
        (51, False, True),
        (50, False, False),
        (50, True, True),
        (40, True, True),
        (40, False, False),
        (39, True, False),
    ],
)
def test_支配しているかは議決権の割合と追加の要件で決める(
    voting: int, condition: bool, expected: bool
) -> None:
    assert is_controlled(voting, condition) is expected
```

<!-- replay: add practice/chapter17/consolidation.py -->
```python
def is_controlled(voting_percent: int, has_additional_condition: bool) -> bool:
    """他の会社の意思決定機関を支配しているとみなすか（簡略版）。

    議決権の過半数、または 40% 以上 50% 以下で追加の要件を満たす場合。
    """
    if voting_percent > 50:
        return True
    return voting_percent >= 40 and has_additional_condition
```

<!-- replay: run -->
```text
18 passed
```

### merge で 2 つの表を結合する

`pd.merge` は、同じ値を持つ行どうしを結び付けます。

```text
>>> import pandas as pd
>>> a = pd.DataFrame({"account": ["cash", "land"], "amount": [5, 10]})
>>> b = pd.DataFrame({"account": ["cash", "loan"], "amount": [2, 7]})
>>> pd.merge(a, b, on="account", how="outer", suffixes=("_p", "_s"))
  account  amount_p  amount_s
0    cash       5.0       2.0
1    land      10.0       NaN
2    loan       NaN       7.0
>>> pd.merge(a, b, on="account", how="inner", suffixes=("_p", "_s"))
  account  amount_p  amount_s
0    cash         5         2
```

- `on="account"` は、結び付ける列です
- `how="outer"` は、**片方にしかない行も残します**。足りない値は NaN になります。`how="inner"` は、両方にある行だけを残すので、合算に使うと、片方だけの科目が**黙って消えます**
- NaN があると、列は小数になります。0 で埋めて、整数に戻します

<!-- replay: imports practice/chapter17/test_consolidation.py -->
```python
import pandas as pd
import pytest

from practice.chapter17.consolidation import (
    combine,
    goodwill,
    goodwill_amortization,
    is_controlled,
    non_controlling_interest,
)
```

<!-- replay: add practice/chapter17/test_consolidation.py -->
```python
def _table(**amounts: int) -> pd.DataFrame:
    return pd.DataFrame(list(amounts.items()), columns=["account", "amount"])


PARENT = _table(
    cash=500,
    other_assets=1_500,
    investment_in_subsidiary=700,
    liabilities=900,
    capital=1_000,
    retained_earnings=800,
)


# 子会社の資産と負債は、時価に直した後の金額
SUBSIDIARY = _table(
    cash=200, other_assets=800, liabilities=300, capital=400, retained_earnings=300
)


def test_同じ科目は足し片方だけの科目も残す() -> None:
    combined = combine(PARENT, SUBSIDIARY)
    assert combined["cash"] == 700
    assert combined["investment_in_subsidiary"] == 700
    assert combined["liabilities"] == 1_200
    assert combined.dtype == "int64"
```

<!-- replay: imports practice/chapter17/consolidation.py -->
```python
import pandas as pd
```

<!-- replay: add practice/chapter17/consolidation.py -->
```python
def combine(parent: pd.DataFrame, subsidiary: pd.DataFrame) -> pd.Series:
    """科目（account）と金額（amount）の 2 つの表を、科目で結合して合算する。"""
    merged = pd.merge(
        parent, subsidiary, on="account", how="outer", suffixes=("_p", "_s")
    ).set_index("account")
    return merged.fillna(0).sum(axis=1).astype("int64")
```

<!-- replay: run -->
```text
19 passed
```

### 相殺消去して連結する

**連結した後も、資産 = 負債 + 純資産**になることを、持分の割合を変えて確かめます。

<!-- replay: imports practice/chapter17/test_consolidation.py -->
```python
import pandas as pd
import pytest

from practice.chapter17.consolidation import (
    combine,
    consolidate,
    goodwill,
    goodwill_amortization,
    is_controlled,
    non_controlling_interest,
    totals,
)
```

<!-- replay: add practice/chapter17/test_consolidation.py -->
```python
def test_連結は投資と子会社の純資産を消してのれんと非支配株主持分を足す() -> None:
    result = consolidate(PARENT, SUBSIDIARY, ownership_percent=80)
    assert result.to_dict() == {
        "cash": 700,
        "other_assets": 2_300,
        "goodwill": 140,
        "liabilities": 1_200,
        "capital": 1_000,
        "retained_earnings": 800,
        "non_controlling_interest": 140,
    }


def test_負ののれんは利益として利益剰余金に加える() -> None:
    parent = _table(
        cash=500,
        other_assets=1_700,
        investment_in_subsidiary=500,
        liabilities=900,
        capital=1_000,
        retained_earnings=800,
    )
    result = consolidate(parent, SUBSIDIARY, ownership_percent=80)
    assert result["goodwill"] == 0
    assert result["retained_earnings"] == 860


@pytest.mark.parametrize("percent", [51, 80, 100])
def test_連結した後も資産は負債と純資産の合計に一致する(percent: int) -> None:
    assets, claims = totals(consolidate(PARENT, SUBSIDIARY, percent))
    assert assets == claims


def test_合計は資産の側と負債と純資産の側に分ける() -> None:
    assert totals(combine(SUBSIDIARY, SUBSIDIARY)) == (2_000, 2_000)
```

資産の科目の一覧を決めておき、そのほかを、負債と純資産の側とします。

<!-- replay: add practice/chapter17/consolidation.py -->
```python
ASSET_ACCOUNTS = ("cash", "other_assets", "investment_in_subsidiary", "goodwill")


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
```

- `set_index("account")["amount"]` は、科目名で金額を取り出せる 1 列にします
- `result.drop(...)` は、指定した科目を除いた新しい Series を返します
- 子会社の**資本金と利益剰余金は、すべて消します**。非支配株主の分は、非支配株主持分として、まとめて足します

<!-- replay: run -->
```text
25 passed
```

### Refactor

持分の確認は `check_ownership`、合算は `combine` に分かれています。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter17
```

```text
27 passed
```

### 予想の答え合わせ

`practice/chapter17/answer.py` に保存して、`uv run python -m practice.chapter17.answer` で実行します。

```python
from lib.chapter17.consolidation import (
    goodwill,
    is_controlled,
    non_controlling_interest,
)

print(goodwill(700, 700, 80), non_controlling_interest(700, 80))
print(is_controlled(45, has_additional_condition=True))
```

```text
140 140
True
```

- 1 つ目の問い: 親会社の持分は 700 × 80% = 560 で、のれんは 700 − 560 = 140 です
- 2 つ目の問い: 700 × 20% = 140 です
- 3 つ目の問い: **あります**。役員の過半数を占めるなど、追加の要件を満たすと、子会社になります

### ノートブックで試す

`notebooks/ch17_merge_and_consolidation.ipynb` を開き、取得原価と持分の割合をスライダーで動かします。負ののれんになる境目を探します。

## 17.5 規則で言うと

1. **合算するときは、片方だけの科目を落とさない**
2. **グループの中の関係は消去する**（投資と子会社の純資産）
3. **連結の後も、貸借が一致することを確かめる**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 合併と株式の取得 | 合併では会社が 1 つになり、株式の取得では、別の会社のまま連結します |
| 非支配株主持分 | 子会社の純資産のうち、親会社以外の株主の分で、連結の純資産に含まれます |
| 関連会社と子会社 | 子会社は支配、関連会社は重要な影響で、処理の方法が違います |

**このモデルが成り立たない場面**: 取得した日だけを扱っています。翌期以降は、のれんの償却、子会社の利益の配分、内部取引と未実現利益の消去が必要です。税効果、段階的な取得、持分法は扱っていません。

## 17.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 取得した日の連結の手順を、順に書いてください |
| 生成 | のれんと償却の年数から、n 年後ののれんの残高を返す関数 `goodwill_balance` を、テストから書いてください（残高は 0 より小さくなりません） |
| 多様 | 時価の純資産 1,000 の会社の 70% を 900 で取得したときの、のれんと非支配株主持分を、手で計算してから確かめてください |
| 交互 | 第 6 章の復習です。17.4 の親会社と子会社を連結した結果で、`is_balanced` と同じ形の確認（資産 = 負債 + 純資産）をしてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 17.3 の手順と見比べます。

    **生成**: 実装の例です。

    ```python
    def goodwill_balance(amount: int, years: int, elapsed: int) -> int:
        return max(amount - goodwill_amortization(amount, years) * elapsed, 0)


    def test_のれんの残高は毎年減る() -> None:
        assert goodwill_balance(140, 20, 0) == 140
        assert goodwill_balance(140, 20, 2) == 126
        assert goodwill_balance(140, 20, 100) == 0
    ```

    **多様**: 非支配株主持分は 300、親会社の持分は 700 で、のれんは 200 です。

    ```python
    def test_多様の解答() -> None:
        assert goodwill(900, 1_000, 70) == 200
        assert non_controlling_interest(1_000, 70) == 300
    ```

    **交互**: 資産と、負債と純資産の合計は、どちらも 3,140 です。

    ```python
    def test_交互の解答() -> None:
        rows = {
            "cash": (500, 200),
            "other_assets": (1_500, 800),
            "investment_in_subsidiary": (700, 0),
            "liabilities": (900, 300),
            "capital": (1_000, 400),
            "retained_earnings": (800, 300),
        }
        tables = [
            pd.DataFrame(
                [(name, values[i]) for name, values in rows.items()],
                columns=["account", "amount"],
            )
            for i in (0, 1)
        ]
        assets, claims = totals(consolidate(tables[0], tables[1], 80))
        assert assets == claims == 3_140
    ```

### 到達チェック

ノートを閉じて、白紙に書き出してください。書けなかった項目は、該当する章に戻ります。

1. 個別原価計算と総合原価計算が、それぞれ向いている作り方（[第 14 章](14-groupby-and-cost-accounting.md)）
2. 直接原価計算と全部原価計算の利益の差が生まれる理由（[第 14 章](14-groupby-and-cost-accounting.md)）
3. 直接材料費の 2 つの差異の式（[第 15 章](15-standard-cost-variances.md)）
4. 一時差異と永久差異の違い（[第 16 章](16-tax-and-deferred-tax.md)）
5. のれんの式と、連結の手順（この章）

??? note "解答（到達チェック）"

    1. 個別原価計算は注文ごとに作る受注生産、総合原価計算は同じ製品の大量生産
    2. 全部原価計算は、売れ残った製品の固定製造原価を在庫として持ち越すから
    3. 価格差異 =（実際単価 − 標準単価）× 実際数量、数量差異 =（実際数量 − 標準数量）× 標準単価
    4. 一時差異は後の期に解消し、税効果の対象になる。永久差異は解消せず、対象外
    5. のれん = 取得原価 − 時価の純資産のうち親会社の持分。時価評価、合算、投資と子会社の純資産の相殺消去、のれん、非支配株主持分

## 17.7 振り返り

- `how="inner"` を使うと、どんな間違いが起きて、なぜ気付きにくいですか
- 連結した貸借対照表を見るだけでは分からないことを、1 つ挙げてください

## 17.8 まとめ

- のれんと非支配株主持分を、端数が合うように計算した
- 2 つの貸借対照表を `merge` で合算し、投資と純資産を相殺消去した
- 支配の判定の境界を、テストで固定した

第 5 部の [第 18 章](18-portfolio-and-capm.md) からは、ファイナンスに戻り、ポートフォリオと資本コストを学びます。
