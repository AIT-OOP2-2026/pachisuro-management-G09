# 担当C：収支記録（Record）設計

- 参考にしたサンプル：注文（Order）

---

## 1. 担当するデータ

収支記録は「どのユーザーが、いつ、どの機種で、いくら使って、いくら回収したか」を記録するデータ。
ユーザー（User）と機種（Machine）のデータに依存し、それぞれのIDだけを持つ。

### 1.1 項目と型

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


### 1.2 モデル定義（models/record.py）

```python
from peewee import Model, ForeignKeyField, DateField, IntegerField
from .db import db
from .user import User
from .machine import Machine


class Record(Model):
    user = ForeignKeyField(User, backref='records')
    machine = ForeignKeyField(Machine, backref='records')
    date = DateField()
    investment = IntegerField()  # 投資額（円）
    payout = IntegerField()      # 回収額（円）

    class Meta:
        database = db

    @property
    def balance(self):
        """収支（回収額 − 投資額）"""
        return self.payout - self.investment
```

---

## 2. 画面設計

| 画面 | URL | 内容 |
|---|---|---|
| 一覧 | `/records/` | 日付・ユーザー名・機種名・種別・投資額・回収額・収支を表で表示。日付の新しい順。収支はプラスなら緑、マイナスなら赤。表の下に合計収支 |
| 登録 | `/records/add` | 日付（初期値は今日）、ユーザー・機種はセレクトボックス、投資額・回収額は数値入力 |
| 編集 | `/records/edit/<id>` | 登録済みの値が入った状態で、全項目を変更できる |

### 入力チェック
- ユーザー・機種が選ばれているか
- 日付が正しい形式で入力されているか（必須）
- 投資額・回収額が0以上の整数か

エラーがある場合は登録せず、画面上部にエラーメッセージを表示する。

---

## 3. 作成するファイル

| ファイル | 内容 |
|---|---|
| `models/record.py` | Recordモデル |
| `routes/record.py` | 一覧・登録・編集のルーティングと入力チェック |
| `templates/record_list.html` | 一覧画面 |
| `templates/record_add.html` | 登録画面 |
| `templates/record_edit.html` | 編集画面 |

共通ファイル（`models/__init__.py`、`routes/__init__.py`、`templates/index.html`）への追記はリーダーにまとめる。

---

### 他の担当とそろえること
- 機種モデルのフィールド名：`name`（機種名）、`kind`（種別）
- ユーザーモデルのフィールド名：`name`（名前）

---
