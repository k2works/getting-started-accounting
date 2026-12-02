---
type: Article
title: "第 6 章: モジュールと例外、財務諸表を作る一巡"
description: "仕訳をデータクラスにして、これまでの章の関数を組み合わせ、損益計算書・貸借対照表・株主資本等変動計算書の金額を作る。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 6 章: モジュールと例外、財務諸表を作る一巡

## 6.1 この章の地図

第 1 部の締めくくりです。仕訳を入力すると、財務諸表の金額が出てくるようにします。前の章で作った関数は、書き直さずに読み込んで使います。

```mermaid
flowchart LR
  A["期首の仕訳"] --> C["残高に集計<br/>第 3 章 post_entries"]
  B["期中と決算整理の仕訳"] --> C
  C --> D["損益計算書<br/>第 2 章の利益の関数"]
  C --> E["株主資本等変動計算書"]
  C --> F["貸借対照表<br/>第 1 章の等式"]
  D --> E --> F
```

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 簿記の一巡、決算整理、財務諸表のつながり、企業会計原則の一般原則 |
| 新しく使う Python | モジュールの読み込み、データクラス（`dataclass`） |
| あわせて出てくる | 例外クラス（自分で作る例外）。`raise` は、第 1 章で名前だけ紹介しました |
| ファイル | `lib/chapter06/statements.py`、`test/chapter06/` |
| 前提 | [第 1 章](01-preparation-and-first-test.md) 〜 [第 5 章](05-control-flow-and-inventory.md) |

| 会計の言葉 | コードの名前 |
| :--- | :--- |
| 仕訳 1 件 | `JournalEntry` |
| 勘定の種類（資産・負債・純資産・収益・費用） | `ACCOUNT_TYPES` |
| 財務諸表の主な金額 | `FinancialStatements` |
| 一巡の手続き | `build_statements` |

## 6.2 予想する

期首に、現金 1,000,000 円の出資だけがある会社です（税金は考えません）。1 年間の取引と決算整理は、次のとおりです。

| 借方 | 貸方 | 金額（円） | 内容 |
| :--- | :--- | ---: | :--- |
| 現金 | 借入金 | 500,000 | 借入れ |
| 備品 | 現金 | 400,000 | 備品を買う |
| 仕入 | 買掛金 | 600,000 | 掛けで仕入れる |
| 売掛金 | 売上 | 900,000 | 掛けで売る |
| 現金 | 売掛金 | 500,000 | 回収 |
| 給料 | 現金 | 150,000 | 給料の支払い |
| 支払利息 | 現金 | 10,000 | 利息の支払い |
| 現金 | 資本金 | 200,000 | 追加の出資 |
| 繰越利益剰余金 | 現金 | 30,000 | 配当（準備金の積立は省く） |
| 繰越商品 | 仕入 | 100,000 | 決算整理: 期末に残った商品 |
| 減価償却費 | 減価償却累計額 | 80,000 | 決算整理: 減価償却 |
| 貸倒引当金繰入 | 貸倒引当金 | 8,000 | 決算整理: 貸倒引当金 |

1. この 1 年の利益は、いくらですか
2. 期末の純資産は、いくらですか
3. 配当の 30,000 円を 50,000 円に変えると、利益はいくら変わりますか

## 6.3 一巡と財務諸表の考え方

### 簿記の一巡

1. 期中の取引を仕訳する
2. 勘定に転記して、決算整理前の試算表を作る
3. **決算整理仕訳**をする（商品、減価償却、引当金、経過勘定など）
4. 決算整理後の試算表から、財務諸表を作る

期末に残った商品は、仕入から**繰越商品**に移します。こうすると、「仕入」勘定の残りが**売上原価**になります（期首の商品があるときは、先に繰越商品から仕入に移します）。

預金の帳簿残高と銀行の残高が違うときは、**銀行勘定調整表**で原因を調べてから、必要な修正の仕訳をします。

### 3 つの表のつながり

| 表 | 示すもの | つながり |
| :--- | :--- | :--- |
| 損益計算書 | 期間の経営成績 | 利益が、株主資本等変動計算書の増加になる |
| 株主資本等変動計算書 | 期間の純資産の変動 | 期首 + 出資 + 利益 − 配当 = 期末（この章の取引の場合） |
| 貸借対照表 | 期末の財政状態 | 期末の純資産が、株主資本等変動計算書の期末残高と一致する |

株式会社が毎年作る**計算書類**は、貸借対照表、損益計算書、株主資本等変動計算書、個別注記表です（会社法 第 435 条第 2 項、会社計算規則 第 59 条）。中小企業向けには、「中小企業の会計に関する指針」が公表されています。条文は 2026-12-01 に [e-Gov 法令検索](https://laws.e-gov.go.jp/) で確認しました。

### 企業会計原則の一般原則

企業会計原則は、実務の中で一般に公正妥当と認められた考え方をまとめた基準です。その一般原則は、次の 7 つです（要約は筆者によります。2026-12-01 に [Wikibooks の掲載](https://ja.wikibooks.org/wiki/%E4%BC%81%E6%A5%AD%E4%BC%9A%E8%A8%88%E5%8E%9F%E5%89%87)で確認した二次の情報で、公的機関の原文は確認していません）。

| 原則 | 要点 |
| :--- | :--- |
| 真実性の原則 | 財政状態と経営成績について、真実な報告をする |
| 正規の簿記の原則 | すべての取引を、正しい帳簿に記録する |
| 資本取引・損益取引区分の原則 | 出資などの取引と、損益の取引を混同しない |
| 明瞭性の原則 | 利用者が判断を誤らないように、分かりやすく表示する |
| 継続性の原則 | 一度選んだ処理の方法は、みだりに変えない |
| 保守主義の原則 | 財政に不利な可能性があるときは、慎重に処理する |
| 単一性の原則 | 目的が違う表を作っても、もとの記録は 1 つにする |

## 6.4 プログラミング

### モジュール、データクラス、例外

1 つの `.py` ファイルは、1 つの**モジュール**です。`from lib.chapter03.journal import post_entries` は、第 3 章のモジュールから、関数を読み込みます。

**データクラス**は、名前の付いた値をまとめる型を、短く作る書き方です。

```text
>>> from dataclasses import dataclass
>>> @dataclass(frozen=True)
... class Price:
...     name: str
...     yen: int
...
>>> p = Price("りんご", 120)
>>> p.yen
120
>>> p
Price(name='りんご', yen=120)
>>> p == Price("りんご", 120)
True
```

- `@dataclass` を付けると、作り方・表示・比較（`==`）が自動で用意されます
- `frozen=True` は、作った後で値を書き換えられないようにします。記録した仕訳を、こっそり変えられません
- `__post_init__` という名前の関数を書くと、値を作った直後に呼ばれます。**おかしな値のものを、作らせない**ために使います

**例外クラス**は、`class UnknownAccountError(ValueError):` のように、既にある例外を引き継いで作ります。呼び出し側は、この名前で原因を区別できます。`ValueError` としても受け取れます。

### Red と Green: 仕訳のデータクラス

この章では、前の章の完成形（`lib.chapter03` など）を読み込んで使います。`practice/chapter06/test_statements.py` を書きます。

<!-- replay: imports practice/chapter06/test_statements.py -->
```python
import pytest

from practice.chapter06.statements import (
    JournalEntry,
    UnknownAccountError,
    to_balances,
    total_by_type,
)
```

<!-- replay: add practice/chapter06/test_statements.py -->
```python
OPENING = [
    JournalEntry("現金", "資本金", 1_000_000),
]
PERIOD = [
    JournalEntry("現金", "借入金", 500_000),
    JournalEntry("備品", "現金", 400_000),
    JournalEntry("仕入", "買掛金", 600_000),
    JournalEntry("売掛金", "売上", 900_000),
    JournalEntry("現金", "売掛金", 500_000),
    JournalEntry("給料", "現金", 150_000),
    JournalEntry("支払利息", "現金", 10_000),
    JournalEntry("現金", "資本金", 200_000),
    JournalEntry("繰越利益剰余金", "現金", 30_000),
    # 決算整理: 期末の商品、減価償却、貸倒引当金
    JournalEntry("繰越商品", "仕入", 100_000),
    JournalEntry("減価償却費", "減価償却累計額", 80_000),
    JournalEntry("貸倒引当金繰入", "貸倒引当金", 8_000),
]


def test_仕訳は科目と金額を持つ() -> None:
    entry = JournalEntry("現金", "資本金", 100)
    assert (entry.debit, entry.credit, entry.amount) == ("現金", "資本金", 100)


@pytest.mark.parametrize(("debit", "credit"), [("現金", "雑"), ("雑", "現金")])
def test_登録していない勘定科目は受け付けない(debit: str, credit: str) -> None:
    with pytest.raises(UnknownAccountError, match="雑"):
        JournalEntry(debit, credit, 100)


def test_登録していない勘定科目のエラーはValueErrorでもある() -> None:
    assert issubclass(UnknownAccountError, ValueError)


def test_おかしな金額の仕訳は作るときに断る() -> None:
    with pytest.raises(ValueError, match="1 円以上"):
        JournalEntry("現金", "資本金", 0)


def test_仕訳から残高を作る() -> None:
    assert to_balances(OPENING) == {"現金": 1_000_000, "資本金": -1_000_000}


def test_種類ごとの合計はふだん増える側をプラスにする() -> None:
    balances = to_balances(PERIOD)
    assert total_by_type(balances, "収益") == 900_000
    assert total_by_type(balances, "負債") == 1_100_000
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter06.statements'
```

勘定科目の種類を辞書にします。金額の確認は、第 3 章の `post_entries` に任せます（同じ条件を 2 回書きません）。`practice/chapter06/statements.py` です。

<!-- replay: set practice/chapter06/statements.py -->
```python
from dataclasses import dataclass

from lib.chapter02.income_statement import (
    gross_profit,
    operating_profit,
    ordinary_profit,
)
from lib.chapter03.journal import post_entries

# この章で使う勘定科目と、その種類。減価償却累計額と貸倒引当金は、資産を減らす科目
ACCOUNT_TYPES = {
    "現金": "資産",
    "売掛金": "資産",
    "繰越商品": "資産",
    "備品": "資産",
    "減価償却累計額": "資産",
    "貸倒引当金": "資産",
    "買掛金": "負債",
    "借入金": "負債",
    "資本金": "純資産",
    "繰越利益剰余金": "純資産",
    "売上": "収益",
    "仕入": "費用",
    "給料": "費用",
    "減価償却費": "費用",
    "貸倒引当金繰入": "費用",
    "支払利息": "費用",
}


# ふだん借方が増える種類
DEBIT_TYPES = ("資産", "費用")


PROFIT_AND_LOSS_TYPES = ("収益", "費用")


class UnknownAccountError(ValueError):
    """登録していない勘定科目。"""


@dataclass(frozen=True)
class JournalEntry:
    """仕訳 1 件。作るときに、勘定科目と金額を確かめる。"""

    debit: str
    credit: str
    amount: int

    def __post_init__(self) -> None:
        for account in (self.debit, self.credit):
            if account not in ACCOUNT_TYPES:
                raise UnknownAccountError(f"登録していない勘定科目: {account}")
        post_entries([(self.debit, self.credit, self.amount)])


def to_balances(entries: list[JournalEntry]) -> dict[str, int]:
    """仕訳を勘定ごとに集計する（借方がプラス）。"""
    return post_entries([(e.debit, e.credit, e.amount) for e in entries])


def total_by_type(balances: dict[str, int], account_type: str) -> int:
    """種類ごとの残高の合計を、ふだん増える側をプラスにして返す。"""
    total = sum(
        value
        for account, value in balances.items()
        if ACCOUNT_TYPES[account] == account_type
    )
    return total if account_type in DEBIT_TYPES else -total
```

- `減価償却累計額` と `貸倒引当金` は、種類を「資産」にします。貸方に残高がたまるので、資産の合計を**減らします**
- `total_by_type` は、負債・純資産・収益の符号を反対にして、どの種類もふだん増える側がプラスになるようにします

<!-- replay: run -->
```text
7 passed
```

### 財務諸表を作る

結果もデータクラスにまとめます。テストでは、期待する値をまとめて 1 回で比べます。

<!-- replay: imports practice/chapter06/test_statements.py -->
```python
from dataclasses import FrozenInstanceError

import pytest

from lib.chapter01.balance_sheet import is_balanced
from practice.chapter06.statements import (
    FinancialStatements,
    JournalEntry,
    UnknownAccountError,
    build_statements,
    to_balances,
    total_by_type,
)
```

<!-- replay: add practice/chapter06/test_statements.py -->
```python
def test_仕訳と財務諸表は作った後で書き換えられない() -> None:
    entry = JournalEntry("現金", "資本金", 100)
    with pytest.raises(FrozenInstanceError):
        entry.amount = 200  # type: ignore[misc]
    statements = build_statements([entry], [])
    with pytest.raises(FrozenInstanceError):
        statements.profit = 1  # type: ignore[misc]


def test_一巡の結果から財務諸表を作る() -> None:
    assert build_statements(OPENING, PERIOD) == FinancialStatements(
        sales=900_000,
        cost_of_sales=500_000,
        gross=400_000,
        operating=162_000,
        profit=152_000,
        assets=2_422_000,
        liabilities=1_100_000,
        opening_net_assets=1_000_000,
        share_issue=200_000,
        dividends=30_000,
        net_assets=1_322_000,
    )


def test_株主資本等変動計算書の期末残高は貸借対照表の純資産と一致する() -> None:
    s = build_statements(OPENING, PERIOD)
    closing = s.opening_net_assets + s.share_issue + s.profit - s.dividends
    assert closing == s.net_assets
    assert is_balanced(s.assets, s.liabilities, closing)


def test_期中の取引がなければ期首のままになる() -> None:
    assert build_statements(OPENING, []) == FinancialStatements(
        sales=0,
        cost_of_sales=0,
        gross=0,
        operating=0,
        profit=0,
        assets=1_000_000,
        liabilities=0,
        opening_net_assets=1_000_000,
        share_issue=0,
        dividends=0,
        net_assets=1_000_000,
    )


def test_期首の仕訳に損益の科目があれば受け付けない() -> None:
    with pytest.raises(ValueError, match="期首"):
        build_statements([JournalEntry("現金", "売上", 100)], [])
```

<!-- replay: add practice/chapter06/statements.py -->
```python
@dataclass(frozen=True)
class FinancialStatements:
    """3 つの財務諸表の主な金額。"""

    sales: int
    cost_of_sales: int
    gross: int
    operating: int
    profit: int
    assets: int
    liabilities: int
    opening_net_assets: int
    share_issue: int
    dividends: int
    net_assets: int


def build_statements(
    opening: list[JournalEntry], period: list[JournalEntry]
) -> FinancialStatements:
    """期首の残高の仕訳と、期中・決算整理の仕訳から、財務諸表を作る。

    税金は扱わないので、profit は経常利益であり、当期純利益でもある。
    繰越利益剰余金への仕訳は、配当だけとする。
    """
    start = to_balances(opening)
    if any(ACCOUNT_TYPES[a] in PROFIT_AND_LOSS_TYPES for a in start):
        raise ValueError("期首の仕訳に、収益や費用の科目は使えない")
    moves = to_balances(period)
    closing = to_balances(opening + period)

    sales = total_by_type(moves, "収益")
    cost_of_sales = moves.get("仕入", 0)
    gross = gross_profit(sales, cost_of_sales)
    interest = moves.get("支払利息", 0)
    expenses = total_by_type(moves, "費用")
    operating = operating_profit(gross, expenses - cost_of_sales - interest)
    return FinancialStatements(
        sales=sales,
        cost_of_sales=cost_of_sales,
        gross=gross,
        operating=operating,
        profit=ordinary_profit(operating, 0, interest),
        assets=total_by_type(closing, "資産"),
        liabilities=total_by_type(closing, "負債"),
        opening_net_assets=total_by_type(start, "純資産"),
        share_issue=-moves.get("資本金", 0),
        dividends=moves.get("繰越利益剰余金", 0),
        net_assets=total_by_type(closing, "資産") - total_by_type(closing, "負債"),
    )
```

- 損益と純資産の変動は、**期中の仕訳だけ**（`moves`）から求めます。貸借対照表の残高は、**期首と期中を合わせて**（`closing`）求めます
- 販売費及び一般管理費は、費用の合計から、売上原価と支払利息を除いた額です
- この章では税金を扱わないので、`profit` は、経常利益であり当期純利益でもあります
- `opening + period` は、2 つのリストをつないだ新しいリストです

<!-- replay: run -->
```text
12 passed
```

### Refactor

利益の計算は第 2 章、集計は第 3 章の関数を使いました。この章に新しく書いたのは、勘定の種類と、表のつなぎ方だけです。完成形は `lib/chapter06/statements.py` です。章のテストは次のとおりです。

```bash
uv run pytest test/chapter06
```

```text
12 passed
```

### 予想の答え合わせ

`practice/chapter06/answer.py` に保存して、`uv run python -m practice.chapter06.answer` で実行します。

```python
from lib.chapter06.statements import JournalEntry, build_statements

opening = [JournalEntry("現金", "資本金", 1_000_000)]


def period(dividend: int) -> list[JournalEntry]:
    rows = [
        ("現金", "借入金", 500_000),
        ("備品", "現金", 400_000),
        ("仕入", "買掛金", 600_000),
        ("売掛金", "売上", 900_000),
        ("現金", "売掛金", 500_000),
        ("給料", "現金", 150_000),
        ("支払利息", "現金", 10_000),
        ("現金", "資本金", 200_000),
        ("繰越利益剰余金", "現金", dividend),
        ("繰越商品", "仕入", 100_000),
        ("減価償却費", "減価償却累計額", 80_000),
        ("貸倒引当金繰入", "貸倒引当金", 8_000),
    ]
    return [JournalEntry(*row) for row in rows]


for dividend in (30_000, 50_000):
    s = build_statements(opening, period(dividend))
    print(f"配当 {dividend:,}: 利益 {s.profit:,}、期末の純資産 {s.net_assets:,}")
    print(f"  資産 {s.assets:,} = 負債 {s.liabilities:,} + 純資産 {s.net_assets:,}")
```

```text
配当 30,000: 利益 152,000、期末の純資産 1,322,000
  資産 2,422,000 = 負債 1,100,000 + 純資産 1,322,000
配当 50,000: 利益 152,000、期末の純資産 1,302,000
  資産 2,402,000 = 負債 1,100,000 + 純資産 1,302,000
```

- 1 つ目の問い: 利益は 152,000 円です（売上 900,000 − 売上原価 500,000 − 販管費 238,000 − 利息 10,000）
- 2 つ目の問い: 期末の純資産は 1,322,000 円です（期首 1,000,000 + 出資 200,000 + 利益 152,000 − 配当 30,000）
- 3 つ目の問い: 利益は変わりません。配当は費用ではなく、純資産の減少です

`JournalEntry(*row)` の `*` は、組の中身を、順に引数として渡す書き方です。

### ノートブックで試す

`notebooks/ch06_modules_and_statements.ipynb` を開き、「Parameters」のセルで、売上・仕入・配当を変えて、上から順に実行します。この章のノートブックには、スライダーはありません。

## 6.5 規則で言うと

1. **正しくない値のデータは、作れないようにする**（`__post_init__`）
2. **前の章の関数を読み込んで使う。** 式をコピーしない
3. **表のつながりを、テストにする。** 期末の純資産は、2 つの道で求めて一致させる

| 混同しやすい点 | 違い |
| :--- | :--- |
| 配当と費用 | 配当は利益の分配で、費用ではありません |
| 出資と収益 | 出資は純資産を増やしますが、収益ではありません（資本取引と損益取引の区分） |
| 仕入と売上原価 | 期末の商品を繰越商品に移した後の仕入の残りが、売上原価になります |

**このモデルが成り立たない場面**: 勘定科目は、この章で使うものだけです。税金、準備金の積立、固定資産の売却などは扱いません。期首の仕訳は、貸借対照表の科目だけという約束で、残高がマイナスの現金も断りません。

## 6.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、一巡の 4 つの手順を書いてください |
| 生成 | 仕訳のリストから、指定した勘定科目の残高を返す関数 `account_balance` を、テストから書いてください。仕訳がない科目は 0 です |
| 多様 | 6.2 の取引から借入れの仕訳を除くと、利益、資産、負債はどう変わりますか |
| 交互 | 第 4 章の復習です。400,000 円の備品を耐用年数 5 年の定額法で償却すると、1 年分はいくらで、6.2 の減価償却費と一致しますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 6.3 の一巡と見比べます。

    **生成**: 実装の例です。

    ```python
    def account_balance(entries: list[JournalEntry], account: str) -> int:
        return to_balances(entries).get(account, 0)


    def test_科目の残高() -> None:
        entries = [JournalEntry("現金", "資本金", 100)]
        assert account_balance(entries, "現金") == 100
        assert account_balance(entries, "売上") == 0
    ```

    **多様**: 利益は変わりません。資産と負債が、500,000 円ずつ減ります。この例では、現金の残高は 1,110,000 円になります。

    ```python
    def test_多様の解答() -> None:
        entries = [
            JournalEntry("備品", "現金", 400_000),
            JournalEntry("現金", "資本金", 200_000),
        ]
        s = build_statements([JournalEntry("現金", "資本金", 1_000_000)], entries)
        assert (s.profit, s.assets, s.liabilities) == (0, 1_200_000, 0)
    ```

    **交互**: 400,000 ÷ 5 = 80,000 円で、一致します。

    ```python
    def test_交互の解答() -> None:
        assert straight_line_depreciation(400_000, 5) == 80_000
    ```

### 到達チェック

ノートを閉じて、白紙に書き出してください。書けなかった項目は、該当する章に戻ります。

1. 貸借対照表の 3 つの部と、資産の部の 3 つの区分（[第 1 章](01-preparation-and-first-test.md)）
2. 損益計算書の 5 つの利益を、上から順に（[第 2 章](02-data-types-and-variables.md)）
3. 勘定の 5 つの種類と、それぞれが増える側（[第 3 章](03-containers-and-journal.md)）
4. 決算整理の例を 4 つ（[第 4 章](04-functions-and-adjustments.md)、[第 5 章](05-control-flow-and-inventory.md)）
5. 企業会計原則の一般原則 7 つ（この章）

??? note "解答（到達チェック）"

    1. 資産・負債・純資産。資産の部は、流動資産・固定資産・繰延資産
    2. 売上総利益、営業利益、経常利益、税引前当期純利益、当期純利益
    3. 資産と費用は借方、負債・純資産・収益は貸方で増える
    4. 売上原価の算定（期末の商品）、減価償却、貸倒引当金、経過勘定、棚卸減耗費と商品評価損などから 4 つ
    5. 真実性、正規の簿記、資本取引・損益取引区分、明瞭性、継続性、保守主義、単一性

## 6.7 振り返り

- 財務諸表のつながりが崩れる入力を作れますか。作れないとしたら、なぜですか
- 第 1 部で、一番つまずいた所はどこでしたか

## 6.8 まとめ

- 仕訳をデータクラスにして、おかしな仕訳を作れないようにした
- 前の章の関数を組み合わせて、3 つの表の金額と、そのつながりを確かめた

第 1 部はここまでです。第 2 部の [第 7 章](07-plotting-and-break-even.md) では、図の描き方を学び、損益分岐点を分析します。
