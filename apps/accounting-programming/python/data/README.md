# data

`company.csv` は、学習用に作った**架空の会社**の 3 期分の財務データです。実在の会社のものではありません。

- 金額の単位は千円です。`employees` は人、`shares_thousand` は千株、`share_price_yen` は円です
- 行が項目、列が期（FY1 が最も古い）です
- `tangible_assets` は、減価償却累計額を引いた後の帳簿価額です
- 利息と配当は、発生した期にそのまま受け払いすると仮定します
- 売上原価は、すべて商品の仕入れから成ると仮定します
- `external_purchases` は、付加価値の計算に使う外部からの購入額（仮の値）です

貸借の一致と、期をまたぐ残高のつながりは、`test/tools/test_company_data.py` で確かめます。

## 項目の名前

| 項目 | 意味 | 項目 | 意味 |
| :--- | :--- | :--- | :--- |
| `cash` | 現金 | `sales` | 売上高 |
| `receivables` | 売上債権 | `cost_of_sales` | 売上原価 |
| `inventories` | 棚卸資産 | `personnel_expenses` | 人件費 |
| `tangible_assets` | 有形固定資産 | `depreciation` | 減価償却費 |
| `investment_securities` | 投資有価証券 | `other_selling_expenses` | その他の販売費 |
| `payables` | 仕入債務 | `interest_dividend_income` | 受取利息・配当 |
| `income_taxes_payable` | 未払法人税等 | `interest_expense` | 支払利息 |
| `short_term_loans` | 短期借入金 | `gain_on_sale` | 固定資産の売却益 |
| `long_term_loans` | 長期借入金 | `income_taxes` | 法人税等 |
| `capital` | 資本金 | `acquisition_tangible` | 有形固定資産の取得 |
| `retained_earnings` | 利益剰余金 | `proceeds_sale_tangible` | 有形固定資産の売却収入 |
| `acquisition_securities` | 有価証券の取得 | `long_term_borrowing` | 長期借入れ |
| `long_term_repayment` | 長期借入金の返済 | `share_issue` | 株式の発行 |
| `dividends_paid` | 配当の支払 | `external_purchases` | 外部からの購入額（仮の値） |
| `employees` | 従業員数 | `shares_thousand` | 発行済株式数（千株） |
| `share_price_yen` | 株価（円） | | |
