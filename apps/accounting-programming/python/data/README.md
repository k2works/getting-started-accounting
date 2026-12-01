# data

`company.csv` は、学習用に作った**架空の会社**の 3 期分の財務データです。実在の会社のものではありません。

- 金額の単位は千円です。`employees` は人、`shares_thousand` は千株、`share_price_yen` は円です
- 行が項目、列が期（FY1 が最も古い）です
- `tangible_assets` は、減価償却累計額を引いた後の帳簿価額です
- 利息と配当は、発生した期にそのまま受け払いすると仮定します
- 売上原価は、すべて商品の仕入れから成ると仮定します
- `external_purchases` は、付加価値の計算に使う外部からの購入額（仮の値）です

貸借の一致と、期をまたぐ残高のつながりは、`test/tools/test_company_data.py` で確かめます。
