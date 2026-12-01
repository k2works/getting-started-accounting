---
type: Article
title: "会計・ファイナンスのためのプログラミング入門"
description: "会計とファイナンスの基本の式を題材に、Python の基礎・可視化・数値計算・データ分析をテストを書きながら学ぶ記事シリーズ。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 会計・ファイナンスのためのプログラミング入門

会計とファイナンスの基本の式を題材に、Python を学ぶ記事シリーズです。式を自分の手でコードにして、テストで確かめ、Jupyter Notebook のスライダーで値を動かしながら、会計・ファイナンスとプログラミングを同時に身につけます。

章の進め方は、[この記事の読み方](how-to-read.md) を参照してください。

## 対象読者と前提

- 会計・ファイナンスの基本を学びたい学生・社会人の方
- プログラミングは未経験でかまいません。第 1 章で、環境の準備から説明します
- 簿記の知識は要りません。必要な分は、章の中で説明します

この連載は学習用の教材です。実務の会計処理・税務・投資の判断を示すものではありません。

## サンプルコード

サンプルコードは `apps/accounting-programming/python/` にあります。

| ディレクトリ | 中身 |
| :--- | :--- |
| `practice/chapterNN/` | **自分のコードを書く場所**（章ごとに、自分で作ります） |
| `lib/chapterNN/` | 各章の完成した実装（答え合わせ用） |
| `test/chapterNN/` | 各章の完成したテスト（答え合わせ用） |
| `notebooks/` | 数字を動かして試す Jupyter Notebook |
| `data/` | 第 11 章以降で使う、架空の会社の財務データ |

## 章構成

全 20 章の 5 部構成です。第 1 章から順に読むと、前の章で作った関数を使いながら進められます。

### 第 1 部: Python の基礎と簿記・財務諸表

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 1 章](01-preparation-and-first-test.md) | 貸借対照表の等式 | 環境の準備、pytest |
| [第 2 章](02-data-types-and-variables.md) | 損益計算書の利益 | 型と変数 |
| [第 3 章](03-containers-and-journal.md) | 仕訳・勘定・試算表 | リストと辞書 |
| [第 4 章](04-functions-and-adjustments.md) | 決算整理 | 関数 |
| [第 5 章](05-control-flow-and-inventory.md) | 棚卸資産と剰余金の配当 | 制御フロー |
| [第 6 章](06-modules-and-statements.md) | 財務諸表を作る一巡 | モジュール、例外、データクラス |

### 第 2 部: 可視化とシミュレーション

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 7 章](07-plotting-and-break-even.md) | 損益分岐点分析 | matplotlib |
| [第 8 章](08-random-and-risk.md) | 投資のリターンとリスク | 乱数 |

### 第 3 部: 数値計算とデータ分析

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 9 章](09-numpy-and-present-value.md) | 現在価値と投資の評価 | NumPy |
| [第 10 章](10-scipy-and-investment-appraisal.md) | 内部収益率とそのほかの評価方法 | SciPy |
| [第 11 章](11-pandas-and-cash-flow.md) | キャッシュ・フロー計算書 | pandas |
| [第 12 章](12-profitability-and-growth.md) | 収益性と成長性の分析 | pandas の図 |
| [第 13 章](13-safety-productivity-and-stock-indicators.md) | 安全性・生産性・株価の指標 | 復習 |

### 第 4 部: 原価・税務・結合の会計

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 14 章](14-groupby-and-cost-accounting.md) | 原価の集計と原価計算 | データの集約 |
| [第 15 章](15-standard-cost-variances.md) | 標準原価の差異分析 | 復習 |
| [第 16 章](16-tax-and-deferred-tax.md) | 税務会計と税効果会計 | 復習 |
| [第 17 章](17-consolidation-and-goodwill.md) | 企業結合と連結会計 | 表の結合 |

### 第 5 部: ファイナンス

| 章 | 題材 | 主な Python の内容 |
| :--- | :--- | :--- |
| [第 18 章](18-portfolio-and-capm.md) | ポートフォリオと CAPM | 行列と最適化 |
| [第 19 章](19-cost-of-capital-and-valuation.md) | 資本コストと企業価値 | 総合演習 |
| [第 20 章](20-derivatives.md) | デリバティブ | NumPy の条件分岐 |
