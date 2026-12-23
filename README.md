# パチスロ収支管理アプリ

## 1. アプリの概要

ユーザーごとに、パチンコ・スロットの収支（投資額・回収額）を記録・管理するWebアプリです。
「ユーザー・機種・収支記録」の3つのデータを登録・一覧表示・編集でき、トップページのダッシュボードでは登録した収支データをもとにグラフや統計を視覚的に確認できます。

### アピールポイント
- **ユーザー別・機種別・時系列の多角的な分析**：トップページを見るだけで「誰が勝っているか」「どの機種・種別が強いか」「月ごとの収支・累計がどう推移しているか」が一目でわかります。
- **収支のリアルタイム集計**：データベースに収支（回収額 − 投資額）を直接保存せず集計時に計算するため、過去の記録を編集しても一覧やグラフに即座に正確な値が反映されます。
- **見やすいカード風UIと複数グラフ**：トップページはユーザー数・収支記録数のサマリーと各グラフをカード風（`<section>`）に整理し、棒グラフ・円グラフ・折れ線グラフを使い分けて表示します。
- **実用的な一覧機能と入力バリデーション**：ユーザー一覧での総投資額・総回収額・合計収支の表示、収支記録一覧でのユーザー別絞り込み、機種名の重複登録防止や存在チェックなど、日常利用を想定した機能を備えています。

### 画面イメージ

#### 1. トップページ（ダッシュボード・ユーザー別収支ランキング）
![ダッシュボードとユーザー別収支ランキング](images/dashboard.png)

#### 2. ユーザー別 累計収支の推移（ツールチップ表示）
![累計収支の推移とツールチップ](images/cumulative_chart.png)

#### 3. 収支記録一覧（ユーザー別絞り込み・収支の色分け）
![収支記録一覧](images/record_list.png)

## 2. データ設計

### 2.1 ユーザー（User）
| 項目 | フィールド名 | 型 | 必須 | 備考 |
|---|---|---|---|---|
| ID | id | AutoField | ○ | 自動採番 |
| 名前 | name | CharField | ○ | |

※ プロパティとして `total_investment`（総投資額）、`total_payout`（総回収額）、`total_balance`（合計収支）を計算で取得します。

### 2.2 機種（Machine）
| 項目 | フィールド名 | 型 | 必須 | 備考 |
|---|---|---|---|---|
| ID | id | AutoField | ○ | 自動採番 |
| 機種名 | name | CharField | ○ | 重複登録を防止 |
| 種別 | kind | CharField（choices） | ○ | 「パチンコ」または「スロット」 |

### 2.3 収支記録（Record）

| 項目 | フィールド名 | 型 | 必須 | 備考 |
|---|---|---|---|---|
| ID | id | AutoField | ○ | 自動採番 |
| ユーザー | user | ForeignKeyField(User) | ○ | ユーザーIDを保持 |
| 機種 | machine | ForeignKeyField(Machine) | ○ | 機種IDを保持 |
| 日付 | date | DateField | ○ | |
| 投資額 | investment | IntegerField | ○ | 0以上の整数（円） |
| 回収額 | payout | IntegerField | ○ | 0以上の整数（円） |

- **収支（回収額 − 投資額）はデータベースに保存せず、表示・集計するときに計算する。**
  保存すると、投資額や回収額を編集したときに値がずれる原因になるため。

### 2.4 データの関係

```
User (1) ────< (多) Record (多) >──── (1) Machine
```

- 1人のユーザーは複数の収支記録を持つ。
- 1つの機種は複数の収支記録に使われる。
- 収支記録は、ユーザーと機種のIDだけを持つ。

### 2.5 モデル定義

```python
from peewee import *
from .db import db

class User(Model):
    name = CharField()

    class Meta:
        database = db

    @property
    def total_investment(self):
        return sum(record.investment for record in self.records)

    @property
    def total_payout(self):
        return sum(record.payout for record in self.records)

    @property
    def total_balance(self):
        return self.total_payout - self.total_investment

class Machine(Model):
    KIND_CHOICES = [("パチンコ", "パチンコ"), ("スロット", "スロット")]
    name = CharField()
    kind = CharField(choices=KIND_CHOICES)

    class Meta:
        database = db

class Record(Model):
    user = ForeignKeyField(User, backref="records")
    machine = ForeignKeyField(Machine, backref="records")
    date = DateField()
    investment = IntegerField()  # 投資額
    payout = IntegerField()      # 回収額

    class Meta:
        database = db

    @property
    def balance(self):
        """収支（回収額 − 投資額）"""
        return self.payout - self.investment
```

## 3. 画面設計・主な機能

| 画面 | 内容 |
|---|---|
| トップページ（ダッシュボード） | ユーザー数・収支記録数のサマリー、各一覧画面へのナビゲーションリンク（ボタン風）、および Chart.js を用いた以下の集計グラフを表示<br>・**ユーザー別収支ランキング**：総収支の棒グラフ＋順位・総収支・勝率・記録数の表<br>・**機種別収支**：機種別トータル収支の棒グラフ、種別（パチンコ／スロット）ごとの収支棒グラフ、種別ごとの記録件数円グラフ＋機種別一覧表<br>・**ユーザー別 月別収支・累計収支（過去12か月）**：月別収支の折れ線グラフ、および過去12か月より前を出発点とした累計収支の折れ線グラフ（ツールチップで同月の全ユーザーを降順表示） |
| ユーザー一覧 / 登録 / 編集 | 名前の表示・入力。一覧では総投資額・総回収額・合計収支（`plus` / `minus` 色分け）を表示 |
| 機種一覧 / 登録 / 編集 | 機種名と種別の表示・入力（種別はセレクトボックス）。空欄・不正種別・機種名の重複をチェック |
| 収支記録一覧 / 登録 / 編集 | ユーザー・機種をセレクトボックスで選択、日付・投資額・回収額を入力。一覧ではユーザー別の絞り込みが可能で、総投資額・総回収額・合計収支を表示 |

### 入力チェック
- ユーザー・機種が正しく選ばれているか（存在チェックを含む）
- 機種名が空欄でないか、種別が正しいか、同じ機種名がすでに登録されていないか
- 日付が正しい形式（`YYYY-MM-DD`）で入力されているか（必須）
- 投資額・回収額が0以上の整数か

エラーがある場合は登録・更新せず、画面上部にエラーメッセージを表示します。

## 4. ディレクトリ構造

```text
webapp-G09/
├── app.py                  # Flaskアプリ起動・DB初期化・Blueprint登録・ダッシュボード表示
├── seed.py                 # DB初期化および機種初期データの一括登録スクリプト
├── README.md               # 設計・構成・使い方・役割分担
├── models/                 # Peeweeモデル定義
│   ├── __init__.py         # MODELS定義・initialize_database()
│   ├── db.py               # SqliteDatabase接続定義
│   ├── user.py             # Userモデル（name, total_investment, total_payout, total_balance）
│   ├── machine.py          # Machineモデル（name, kind）
│   └── record.py           # Recordモデル（user, machine, date, investment, payout, balance）
├── routes/                 # Blueprintごとのルーティング
│   ├── __init__.py         # blueprintsリスト集約
│   ├── user.py             # /users（一覧・追加・編集）
│   ├── machine.py          # /machines（一覧・追加・編集・バリデーション）
│   └── record.py           # /records（一覧・ユーザー絞り込み・追加・編集・バリデーション）
├── stats/                  # ダッシュボード用の集計処理（担当ごとに分割）
│   ├── __init__.py         # 空ファイル
│   ├── user_stats.py       # ユーザー別集計（ランキング・勝率）
│   ├── machine_stats.py    # 機種別集計（トータル収支・種別比較・記録件数）
│   └── record_stats.py     # 月別・累計収支集計（過去12か月）
├── templates/              # HTMLテンプレート
│   ├── index.html          # トップページ（ダッシュボード・各一覧へのリンク）
│   ├── user_list.html      # ユーザー一覧（総投資・総回収・合計収支表示）
│   ├── user_add.html       # ユーザー登録
│   ├── user_edit.html      # ユーザー編集
│   ├── machine_list.html   # 機種一覧
│   ├── machine_add.html    # 機種登録
│   ├── machine_edit.html   # 機種編集
│   ├── record_list.html    # 収支記録一覧（ユーザー絞り込み・合計表示）
│   ├── record_add.html     # 収支記録登録
│   ├── record_edit.html    # 収支記録編集
│   └── partials/           # ダッシュボード用グラフ描画部品
│       ├── user_chart.html     # ユーザー別グラフ・ランキング表
│       ├── machine_chart.html  # 機種別・種別比較グラフ・一覧表
│       └── record_chart.html   # 月別・累計収支グラフ
└── static/
    └── base-style.css      # 共通スタイルシート（カード風レイアウト・収支の色分け等）
```

## 5. 役割分担と開発ルール

コードは3人で分担し、リーダーはリポジトリ管理・レビュー・進捗サポートに専念する。

| 担当 | 内容（CRUD・初期データ） | ダッシュボード集計（Chart.js） | 主な担当ファイル |
|---|---|---|---|
| 担当A | ユーザー（User）の登録・一覧・編集 | ユーザー別の収支ランキング・勝率（棒グラフ＋表）<br>関数：`user_ranking()` / 変数：`user_chart` | `models/user.py`, `routes/user.py`<br>`templates/user_*.html`<br>`stats/user_stats.py`<br>`templates/partials/user_chart.html` |
| 担当B | 機種（Machine）の登録・一覧・編集、初期データ `seed.py` | 機種別のトータル収支・種別比較・記録件数（棒グラフ・円グラフ＋表）<br>関数：`machine_balance()` / 変数：`machine_chart` | `models/machine.py`, `routes/machine.py`<br>`templates/machine_*.html`, `seed.py`<br>`stats/machine_stats.py`<br>`templates/partials/machine_chart.html` |
| 担当C | 収支記録（Record）の登録・一覧・編集 | ユーザー別の月別収支・累計収支（過去12か月・折れ線グラフ）<br>関数：`monthly_balance_by_user()` / 変数：`record_chart` | `models/record.py`, `routes/record.py`<br>`templates/record_*.html`<br>`stats/record_stats.py`<br>`templates/partials/record_chart.html` |
| リーダー | PRレビュー・マージ、リポジトリ管理、ドキュメント整備、進捗サポート | ― | `README.md` |

### 共通ファイルの編集ルール（コンフリクト対策）

以下のファイルは全員が変更する可能性があるため、**自分の担当分の行だけを追加**する。マージ時にコンフリクトが起きた場合は、両方の変更行を残すように修正する。

#### `app.py`
```python
from stats.user_stats import user_ranking
from stats.record_stats import monthly_balance_by_user
from stats.machine_stats import machine_balance

@app.route('/')
def index():
    return render_template(
        'index.html',
        user_chart=user_ranking(),
        record_chart=monthly_balance_by_user(),
        user_count=User.select().count(),
        record_count=Record.select().count(),
        machine_chart=machine_balance(),
    )
```

#### `templates/index.html`
```html
<!-- <head> の中に1回だけ追加 -->
<script src="[https://cdn.jsdelivr.net/npm/chart.js](https://cdn.jsdelivr.net/npm/chart.js)"></script>

<!-- </body> のすぐ上に各自のグラフ部品を読み込む -->
{% include 'partials/user_chart.html' %}
{% include 'partials/record_chart.html' %}
{% include 'partials/machine_chart.html' %}
```

### ブランチ運用・PRルール
- 必ず最新の `main` から機能ごとのブランチ（例：`feature/record-chart`）を作成して作業する。
- PullRequestの宛先は必ず**グループのリポジトリの `main`** に向けて作成する（fork元に出さないよう注意）。
- メンバー同士でPRの内容を確認・レビューしてからマージする。

## 6. 動作条件（require）

- Python 3.14 or higher

### Python ライブラリ

```text
Flask==3.1.3
peewee==4.5.3
```

### フロントエンドライブラリ
- Chart.js（CDN経由で読み込み）

## 7. 使い方（usage）

1. 必要なライブラリをインストールします。

```bash
$ pip install Flask==3.1.3 peewee==4.5.3
```

2. データベースとテーブルを作成し、機種の初期データを登録します（`seed.py` 内で `initialize_database()` を実行します）。

```bash
$ python seed.py
機種の初期データを登録しました。
```

3. アプリケーションを起動します。

```bash
$ python app.py
# Try accessing "http://localhost:8080" in your browser.
```

4. ブラウザで `http://localhost:8080` にアクセスし、以下の順で操作を行います。
- **ユーザー一覧**：ユーザー名を新規登録する（総投資額・総回収額・合計収支を確認可能）
- **機種一覧**：初期登録された機種（パチンコ・スロット）を確認・追加する
- **収支記録一覧**：ユーザーと機種を選択し、日付・投資額・回収額を登録して収支（回収額 − 投資額）の表示やユーザー別絞り込みを確認する
- **トップページ（ダッシュボード）**：登録したデータをもとに自動集計されたグラフ（ユーザー別ランキング・機種別・種別比較・月別・累計収支）を確認する