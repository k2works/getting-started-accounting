---
type: Article
title: "第 3 章: リストと辞書、仕訳と試算表"
description: "仕訳をリストと辞書で表し、勘定ごとの残高と残高試算表を作る。取得原価と売却損益も計算する。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 3 章: リストと辞書、仕訳と試算表

## 3.1 この章の地図

取引を**仕訳**にして、勘定ごとに集計し、**残高試算表**を作ります。たくさんの値をまとめて持つ、リストと辞書を使います。

![残高試算表の借方と貸方](images/ch03-trial-balance.png)

図は、出資を受けたあと、掛けで仕入れて、掛けで売った会社の残高試算表です。左の列が借方の残高、右の列が貸方の残高です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 仕訳、勘定、残高試算表、取得原価と売却損益 |
| 新しく使う Python | リストとタプル、辞書（繰り返しの `for` も少し使います） |
| ファイル | `lib/chapter03/journal.py`、`test/chapter03/` |
| 前提 | [第 2 章](02-data-types-and-variables.md) |

| 会計の言葉 | コードでの表し方 |
| :--- | :--- |
| 仕訳 1 件 | `("現金", "資本金", 500_000)`（借方、貸方、金額） |
| 仕訳帳 | 仕訳のリスト |
| 勘定の残高 | 辞書。借方の残高はプラス、貸方の残高はマイナス |
| 残高試算表の合計 | `trial_balance` の戻り値 |

## 3.2 予想する

次の 4 つの取引をした会社があります（税金は考えません）。

1. 出資を受けて、現金 500,000 円で会社を始めた
2. 商品 300,000 円を掛けで仕入れた
3. 商品を 450,000 円で掛けで売った
4. 売掛金のうち 200,000 円を現金で回収した

問いです。

1. 現金の残高はいくらですか。借方と貸方のどちらの残高ですか
2. 残高試算表の借方の合計は、いくらですか
3. もし 1 件の仕訳の金額を、**借方と貸方の両方で**同じ額だけ間違えたら、試算表の左右の合計は一致しなくなるでしょうか

## 3.3 仕訳の考え方

簿記では、1 つの取引を、**借方**（左）と**貸方**（右）の 2 つに分けて記録します。左右の金額は同じです。どの勘定がどちらで増えるかは、勘定の種類で決まります。

| 勘定の種類 | 増えるとき | 減るとき | 例 |
| :--- | :--- | :--- | :--- |
| 資産 | 借方 | 貸方 | 現金、売掛金、建物 |
| 負債 | 貸方 | 借方 | 買掛金、借入金 |
| 純資産 | 貸方 | 借方 | 資本金 |
| 収益 | 貸方 | 借方 | 売上 |
| 費用 | 借方 | 貸方 | 仕入、給料 |

仕訳は、勘定ごとに集計し（転記）、残高を一覧にします（試算表）。その後の決算の流れは、第 6 章で一巡します。

### この章で扱う取引と、表で整理する取引

| 取引 | 仕訳の考え方 |
| :--- | :--- |
| 現金の取引と掛けの取引 | 掛けは、代金を後で受け取る（**売掛金**）、後で払う（**買掛金**） |
| 返品・値引 | もとの仕訳の借方と貸方を入れ替えた仕訳で、取り消す |
| 手形 | 支払いを約束する証券。受け取れば**受取手形**、支払う側は**支払手形** |
| 割引・割戻 | 会計基準の適用の有無で扱いが分かれるので、この章では扱わない |
| 収益認識 | 売上をいつ、いくらで計上するかには、収益認識の会計基準がある。この章では扱わない |

有価証券や固定資産を買ったときの**取得原価**は、購入代価に、手数料などの**付随費用**を足した額です。売ったときは、売却価額と帳簿価額の差が**売却損益**です。

この章の仕訳の分け方は、仕入を「仕入」勘定、売上を「売上」勘定に記録する方法です。期末の商品の調整は第 5・6 章で扱います。

## 3.4 プログラミング

### リストと辞書

**リスト**（`[ ]`）は順に並べた値の集まり、**タプル**（`( )`）は決まった数の値の組です。**辞書**（`{ }`）は、**キー**を指定して値を取り出します。`uv run python` で試します。

```text
>>> entry = ("現金", "資本金", 500_000)
>>> debit, credit, amount = entry
>>> amount
500000
>>> journal = [entry]
>>> journal.append(("仕入", "買掛金", 300_000))
>>> len(journal)
2
>>> balances = {}
>>> balances["現金"] = 500_000
>>> balances.get("売掛金", 0)
0
>>> for account, balance in balances.items():
...     print(account, balance)
...
現金 500000
```

- `debit, credit, amount = entry` は、組の 3 つの値に、順に名前を付けます
- `append` は、リストの末尾に値を足します
- `get(キー, 0)` は、キーがなければ `0` を返します
- `for 名前 in 集まり:` は、集まりの値を 1 つずつ取り出して、字下げした処理を繰り返します（`...` は、入力の続きの記号です。最後に空の行で Enter を押します）

### Red と Green: 仕訳を勘定に集計する

`practice/chapter03/` を作り、`test_journal.py` にテストを書きます。

<!-- replay: imports practice/chapter03/test_journal.py -->
```python
import pytest

from practice.chapter03.journal import post_entries
```

<!-- replay: add practice/chapter03/test_journal.py -->
```python
def test_借方は残高を増やし貸方は残高を減らす() -> None:
    assert post_entries([("現金", "資本金", 500_000)]) == {
        "現金": 500_000,
        "資本金": -500_000,
    }


def test_同じ勘定科目は合計する() -> None:
    entries = [
        ("現金", "資本金", 500_000),
        ("仕入", "現金", 200_000),
    ]
    assert post_entries(entries) == {
        "現金": 300_000,
        "資本金": -500_000,
        "仕入": 200_000,
    }


def test_仕訳がなければ残高もない() -> None:
    assert post_entries([]) == {}


def test_返品は逆の仕訳で取り消す() -> None:
    entries = [
        ("仕入", "買掛金", 300_000),
        ("買掛金", "仕入", 50_000),
    ]
    assert post_entries(entries) == {"仕入": 250_000, "買掛金": -250_000}
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter03.journal'
```

借方に金額を足し、貸方から引きます。残高の符号で、どちら側の残高かが分かります。

<!-- replay: set practice/chapter03/journal.py -->
```python
Entry = tuple[str, str, int]


def post_entries(entries: list[Entry]) -> dict[str, int]:
    balances: dict[str, int] = {}
    for debit, credit, amount in entries:
        balances[debit] = balances.get(debit, 0) + amount
        balances[credit] = balances.get(credit, 0) - amount
    return balances
```

<!-- replay: run -->
```text
4 passed
```

`Entry = tuple[str, str, int]` は、「文字列、文字列、整数の組」という型に、`Entry` という名前を付けています。

### おかしな仕訳を断る

金額が 0 以下の仕訳と、借方と貸方が同じ勘定の仕訳は、受け付けないことにします。

<!-- replay: add practice/chapter03/test_journal.py -->
```python
@pytest.mark.parametrize("amount", [0, -1])
def test_金額が0以下の仕訳は受け付けない(amount: int) -> None:
    with pytest.raises(ValueError, match="1 円以上"):
        post_entries([("現金", "資本金", amount)])


def test_金額が1円の仕訳は受け付ける() -> None:
    assert post_entries([("現金", "資本金", 1)])["現金"] == 1


def test_借方と貸方が同じ勘定科目の仕訳は受け付けない() -> None:
    with pytest.raises(ValueError, match="同じ勘定科目"):
        post_entries([("現金", "現金", 100)])
```

<!-- replay: run -->
```text
3 failed, 5 passed
```

`post_entries` を、次の形に書き換えます。

<!-- replay: set practice/chapter03/journal.py -->
```python
# 仕訳 1 件は、(借方の勘定科目, 貸方の勘定科目, 金額) の組
Entry = tuple[str, str, int]


def post_entries(entries: list[Entry]) -> dict[str, int]:
    """仕訳を勘定ごとに集計する。残高は、借方がプラス、貸方がマイナス。"""
    balances: dict[str, int] = {}
    for debit, credit, amount in entries:
        if amount <= 0:
            raise ValueError("仕訳の金額は 1 円以上でなければならない")
        if debit == credit:
            raise ValueError(f"借方と貸方が同じ勘定科目: {debit}")
        balances[debit] = balances.get(debit, 0) + amount
        balances[credit] = balances.get(credit, 0) - amount
    return balances
```

<!-- replay: run -->
```text
8 passed
```

### 残高試算表

残高がプラスの勘定を借方に、マイナスの勘定を貸方に集めて、それぞれ合計します。

<!-- replay: imports practice/chapter03/test_journal.py -->
```python
import pytest

from practice.chapter03.journal import post_entries, trial_balance
```

<!-- replay: add practice/chapter03/test_journal.py -->
```python
def test_試算表は借方の残高の合計と貸方の残高の合計を返す() -> None:
    balances = {"現金": 300_000, "仕入": 200_000, "資本金": -500_000}
    assert trial_balance(balances) == (500_000, 500_000)


def test_1円の残高も試算表の合計に含める() -> None:
    assert trial_balance({"現金": 1, "資本金": -1}) == (1, 1)


def test_残高の入力が誤っていると試算表の左右は一致しない() -> None:
    balances = {"現金": 300_000, "資本金": -500_000}
    assert trial_balance(balances) == (300_000, 500_000)
```

<!-- replay: add practice/chapter03/journal.py -->
```python
def trial_balance(balances: dict[str, int]) -> tuple[int, int]:
    """残高試算表の (借方の残高の合計, 貸方の残高の合計) を返す。"""
    debit = sum(value for value in balances.values() if value > 0)
    credit = -sum(value for value in balances.values() if value < 0)
    return debit, credit
```

`sum(value for value in balances.values() if value > 0)` は、「残高の値を順に取り出し、0 より大きいものだけを合計する」という意味です。

<!-- replay: run -->
```text
11 passed
```

### 取得原価と売却損益

<!-- replay: imports practice/chapter03/test_journal.py -->
```python
import pytest

from practice.chapter03.journal import (
    acquisition_cost,
    disposal_gain,
    post_entries,
    trial_balance,
)
```

<!-- replay: add practice/chapter03/test_journal.py -->
```python
def test_取得原価は購入代価に付随費用を足した額() -> None:
    assert acquisition_cost(purchase_price=1_000_000, incidental_costs=30_000) == (
        1_030_000
    )


def test_帳簿価額より高く売れば売却益になる() -> None:
    assert disposal_gain(proceeds=1_100_000, book_value=1_030_000) == 70_000


def test_帳簿価額より安く売れば売却損でマイナスになる() -> None:
    assert disposal_gain(proceeds=1_000_000, book_value=1_030_000) == -30_000
```

<!-- replay: add practice/chapter03/journal.py -->
```python
def acquisition_cost(purchase_price: int, incidental_costs: int) -> int:
    """資産の取得原価 = 購入代価 + 付随費用。"""
    return purchase_price + incidental_costs


def disposal_gain(proceeds: int, book_value: int) -> int:
    """売却損益 = 売却価額 − 帳簿価額。プラスは売却益、マイナスは売却損。"""
    return proceeds - book_value
```

<!-- replay: run -->
```text
14 passed
```

### Refactor

テストが通ったまま、各関数に説明を付けます（上の完成形のとおりです）。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter03
```

```text
16 passed
```

### 予想の答え合わせ

`practice/chapter03/answer.py` に保存して、`uv run python -m practice.chapter03.answer` で実行します。

```python
from lib.chapter03.journal import post_entries, trial_balance

entries = [
    ("現金", "資本金", 500_000),
    ("仕入", "買掛金", 300_000),
    ("売掛金", "売上", 450_000),
    ("現金", "売掛金", 200_000),
]
balances = post_entries(entries)
print(f"現金 {balances['現金']:,}")
print(trial_balance(balances))
entries[1] = ("仕入", "買掛金", 390_000)  # 両側とも金額を間違える
print(trial_balance(post_entries(entries)))
```

```text
現金 700,000
(1250000, 1250000)
(1340000, 1340000)
```

- 1 つ目の問い: 現金は 700,000 円の借方の残高（プラス）です
- 2 つ目の問い: 1,250,000 円です
- 3 つ目の問い: 一致したままです。試算表で見つけられるのは、左右が合わない間違いだけです

### ノートブックで試す

`notebooks/ch03_containers_and_journal.ipynb` を開き、仕入と売上の金額をスライダーで動かします。左右の列の高さが、いつも同じになることを確かめます。

## 3.5 規則で言うと

1. **1 つの取引は、借方と貸方に同じ金額で記録する**
2. **残高の側は、勘定の種類で決まる。** この章のコードでは、符号で表した
3. **試算表の一致は、正しさの十分条件ではない**（必要な条件の 1 つです）

| 混同しやすい点 | 違い |
| :--- | :--- |
| 借方・貸方と「借りた・貸した」 | 簿記の借方・貸方は、左と右の呼び名です |
| 売掛金と買掛金 | 売掛金は後で受け取る権利（資産）、買掛金は後で払う義務（負債）です |
| 取得原価と購入代価 | 取得原価には、付随費用を含みます |

**このモデルが成り立たない場面**: 勘定の種類を持たないので、「現金の残高がマイナス」のような、ありえない残高も断りません。第 6 章で、勘定の種類を持たせます。また、残高が 0 になった勘定は、辞書に `0` のまま残ります。

## 3.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 5 つの勘定の種類と、増えるときの側を紙に書いてください |
| 生成 | 残高の辞書から、残高が 0 でない勘定の名前をリストで返す関数 `active_accounts` を、テストから書いてください |
| 多様 | 銀行から 800,000 円を借りて現金で受け取り、そのうち 100,000 円を返した、の 2 件を仕訳にして、残高を求めてください |
| 交互 | 第 2 章の復習です。予想の 4 つの取引だけの会社で、仕入れた商品がすべて売れたとすると、売上総利益はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 3.3 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def active_accounts(balances: dict[str, int]) -> list[str]:
        return [account for account, value in balances.items() if value != 0]


    def test_残高が0の勘定は除く() -> None:
        assert active_accounts({"現金": 100, "売掛金": 0}) == ["現金"]
    ```

    **多様**: 現金は 700,000 円の借方、借入金は 700,000 円の貸方の残高です。

    ```python
    def test_多様の解答() -> None:
        balances = post_entries(
            [("現金", "借入金", 800_000), ("借入金", "現金", 100_000)]
        )
        assert balances == {"現金": 700_000, "借入金": -700_000}
    ```

    **交互**: 売上高 450,000 円から、売上原価 300,000 円を引いて、150,000 円です。

    ```python
    def test_交互の解答() -> None:
        assert gross_profit(450_000, 300_000) == 150_000
    ```

## 3.7 振り返り

- 現金が増えた取引で、貸方に来た勘定を 2 つ挙げてください
- 試算表で見つけられない間違いを、もう 1 つ考えてください

## 3.8 まとめ

- 仕訳をタプル、仕訳帳をリスト、残高を辞書で表した
- 残高試算表の左右の合計は一致するが、それだけで正しいとは言えない

[第 4 章](04-functions-and-adjustments.md) では、関数をくわしく学び、決算整理の計算をします。
