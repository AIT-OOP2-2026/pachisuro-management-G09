# パチンコ収支管理アプリ

## 1. アプリの概要

ユーザーごとに、パチンコ・スロットの収支（投資額・回収額）を記録・管理するアプリ。
サンプルアプリ（注文管理システム）の「ユーザー・製品・注文」の構成をもとに、
「ユーザー・機種・収支記録」の3つのデータを登録・一覧表示・編集できるようにする。

第11回では、登録した収支データをもとにグラフや統計を表示するダッシュボードを追加する。

## 2. データ設計

### 2.1 ユーザー（User）
| 項目 | フィールド名 | 型 | 必須 | 備考 |
|---|---|---|---|---|
| ID | id | AutoField | ○ | 自動採番 |
| 名前 | name | CharField | ○ | |

### 2.2 機種（Machine）
| 項目 | フィールド名 | 型 | 必須 | 備考 |
|---|---|---|---|---|
| ID | id | AutoField | ○ | 自動採番 |
| 機種名 | name | CharField | ○ | |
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

- **収支（回収額 − 投資額）はデータベースに保存せず、表示するときに計算する。**
  保存すると、投資額や回収額を編集したときに値がずれる原因になるため。
  
### 2.4 データの関係

```
User (1) ────< (多) Record (多) >──── (1) Machine
```

- 1人のユーザーは複数の収支記録を持つ。
- 1つの機種は複数の収支記録に使われる。
- 収支記録は、ユーザーと機種のIDだけを持つ。

### 2.5 モデル定義（案）

```python
from peewee import *

class User(BaseModel):
    name = CharField()

class Machine(BaseModel):
    KIND_CHOICES = [("パチンコ", "パチンコ"), ("スロット", "スロット")]
    name = CharField()
    kind = CharField(choices=KIND_CHOICES)

class Record(BaseModel):
    user = ForeignKeyField(User, backref="records")
    machine = ForeignKeyField(Machine, backref="records")
    date = DateField()
    investment = IntegerField()  # 投資額
    payout = IntegerField()      # 回収額

    @property
    def balance(self):
        """収支（回収額 − 投資額）"""
        return self.payout - self.investment
```

## 3. 画面設計

| 画面 | 内容 |
|---|---|
| トップページ | 各データの画面へのリンク（第11回でダッシュボード化） |
| ユーザー一覧 / 登録 / 編集 | 名前の表示・入力 |
| 機種一覧 / 登録 / 編集 | 機種名と種別の表示・入力（種別はセレクトボックス） |
| 収支記録一覧 / 登録 / 編集 | ユーザー・機種をセレクトボックスで選択、日付・投資額・回収額を入力。一覧では収支も表示 |

### 入力チェック
- ユーザー・機種が選ばれているか
- 日付が正しい形式で入力されているか（必須）
- 投資額・回収額が0以上の整数か

エラーがある場合は登録せず、画面上部にエラーメッセージを表示する。

## 4. ディレクトリ構造（第10回時点）

```text
pachinko-balance/
├── app.py                  # Flaskアプリ起動・DB初期化・Blueprint登録
├── seed.py                 # 機種初期データの一括登録スクリプト
├── README.md               # 設計計画・役割分担・ディレクトリ構成
├── models/                 # Peeweeモデル定義
│   ├── __init__.py         # MODELS定義・initialize_database()
│   ├── db.py               # SqliteDatabase接続定義
│   ├── user.py             # Userモデル（name）
│   ├── machine.py          # Machineモデル（name, kind）
│   └── record.py           # Recordモデル（user, machine, date, investment, payout, balance）
├── routes/                 # Blueprintごとのルーティング
│   ├── __init__.py         # blueprintsリスト集約
│   ├── user.py             # /users（一覧・追加・編集）
│   ├── machine.py          # /machines（一覧・追加・編集）
│   └── record.py           # /records（一覧・追加・編集）
├── templates/              # HTMLテンプレート
│   ├── index.html          # トップページ（各一覧画面へのリンク）
│   ├── user_list.html      # ユーザー一覧
│   ├── user_add.html       # ユーザー登録
│   ├── user_edit.html      # ユーザー編集
│   ├── machine_list.html   # 機種一覧
│   ├── machine_add.html    # 機種登録
│   ├── machine_edit.html   # 機種編集
│   ├── record_list.html    # 収支記録一覧
│   ├── record_add.html     # 収支記録登録
│   └── record_edit.html    # 収支記録編集
└── static/
    └── base-style.css      # 共通スタイルシート（収支の色分け等を追加）
```

## 5. 役割分担と編集予定ファイル（第10回）

コードは3人で分担し、リーダーはリポジトリ管理・レビュー・進捗サポートに専念する。

| 担当 | 内容 | 参考サンプル | 編集・追加予定ファイル |
|---|---|---|---|
| 担当A | ユーザー（User）の登録・一覧・編集 | User | `models/user.py`<br>`routes/user.py`<br>`templates/user_list.html`<br>`templates/user_add.html`<br>`templates/user_edit.html` |
| 担当B | 機種（Machine）の登録・一覧・編集、初期データ `seed.py` | Product | `models/machine.py`<br>`routes/machine.py`<br>`templates/machine_list.html`<br>`templates/machine_add.html`<br>`templates/machine_edit.html`<br>`seed.py` |
| 担当C | 収支記録（Record）の登録・一覧・編集 | Order | `models/record.py`<br>`routes/record.py`<br>`templates/record_list.html`<br>`templates/record_add.html`<br>`templates/record_edit.html` |
| リーダー | PRレビューとマージ、リポジトリ管理、ドキュメント整備、進捗サポート | ― | `README.md`（リポジトリ設定・PR確認） |

※ 共通ファイル（`app.py`、`models/__init__.py`、`models/db.py`、`routes/__init__.py`、`templates/index.html`、`static/base-style.css`）は、最初にモデル・DB設定を確定して `main` に揃えたあと、コンフリクトを避けるため調整しながら反映する。

### 担当A：ユーザー
- 一覧画面：登録済みユーザーの名前を表で表示
- 登録画面：名前の入力フォーム（空欄は登録不可）
- 編集画面：名前の変更
- 余裕があれば：同名の重複登録の防止、ユーザーごとの記録件数の表示

### 担当B：機種
- 一覧画面：機種名と種別を表で表示
- 登録画面：機種名の入力、種別のセレクトボックス
- 編集画面：機種名・種別の変更
- 初期データ：`seed.py` で決めた機種を一括登録（`get_or_create` で重複を防ぐ）
- 余裕があれば：種別ごとの並び替え・絞り込み

### 担当C：収支記録
- 一覧画面：日付・ユーザー名・機種名・投資額・回収額・収支を表示（プラス/マイナスで色分け）
- 登録画面：ユーザー・機種はセレクトボックス、日付・投資額・回収額は入力欄
- 編集画面：全項目の変更
- 入力チェック：金額は0以上の整数、日付は必須
- 余裕があれば：一覧の下に合計収支を表示

### リーダー
- PullRequestのレビューとマージ（宛先がfork元になっていないか確認）
- リポジトリ名の変更・管理
- 進捗の確認と、遅れているメンバーのサポート

## 6. 動作条件（require）

- Python 3.14 or higher

### Python ライブラリ

```text
Flask==3.1.3
peewee==4.5.3
```

## 7. 使い方（usage）

1. 必要なライブラリをインストールします。

```bash
$ pip install Flask==3.1.3 peewee==4.5.3
```

2. データベースとテーブルを作成するため、一度アプリを起動してすぐに停止（`Ctrl + C`）します。

```bash
$ python app.py
# 起動ログが表示されたら Ctrl + C で停止
```

※ `seed.py` 内に `initialize_database()` を実行している場合は、この手順をスキップできます。

3. 機種の初期データをデータベースに登録します。

```bash
$ python seed.py
機種の初期データを登録しました。
```

4. アプリケーションを起動します。

```bash
$ python app.py
# Try accessing "http://localhost:8080" in your browser.
```

5. ブラウザで `http://localhost:8080` にアクセスし、以下の順で操作を行います。
   - **ユーザー一覧**：ユーザー名を新規登録する
   - **機種一覧**：初期登録された機種（パチンコ・スロット）を確認・追加する
   - **収支記録一覧**：ユーザーと機種を選択し、日付・投資額・回収額を登録して収支（回収額 − 投資額）の表示を確認する