
from models import Machine, initialize_database


# 初期データ
machines = [
    ("P大海物語5", "パチンコ"),
    ("Pリゼロ鬼がかり", "パチンコ"),
    ("Pエヴァンゲリオン15", "パチンコ"),
    ("スマスロ北斗の拳", "スロット"),
    ("LモンキーターンV", "スロット"),
    ("NEWキングハナハナ", "スロット"),
]


def seed_machines():
    for name, kind in machines:
        Machine.get_or_create(name=name, kind=kind)


if __name__ == "__main__":
    initialize_database()
    seed_machines()
    print("機種の初期データを登録しました。")
