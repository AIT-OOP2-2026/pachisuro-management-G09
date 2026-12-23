
"""
機種別の収支と種別ごとの記録件数を集計するモジュール。
"""

from peewee import fn, JOIN
from models import Machine, Record


def machine_balance():
    """
    機種別のトータル収支と種別ごとの収支・記録件数を集計する。

    Returns:
        dict: 機種別・種別別の集計結果
    """

    # 機種ごとの収支と記録件数を集計する
    machine_query = (
        Machine
        .select(
            Machine,
            fn.COALESCE(
                fn.SUM(Record.payout - Record.investment), 0
            ).alias('total'),
            fn.COUNT(Record.id).alias('count')
        )
        .join(Record, JOIN.LEFT_OUTER)
        .group_by(Machine)
        .order_by(
            fn.COALESCE(
                fn.SUM(Record.payout - Record.investment), 0
            ).desc()
        )
    )

    machines = []

    for machine in machine_query:
        machines.append({
            'name': machine.name,
            'kind': machine.kind,
            'total': int(machine.total),
            'count': int(machine.count)
        })

    # 種別ごとの集計結果を初期化する
    kind_labels = ['パチンコ', 'スロット']

    kind_totals = {
        'パチンコ': 0,
        'スロット': 0
    }

    kind_counts = {
        'パチンコ': 0,
        'スロット': 0
    }

    # 種別ごとの収支と記録件数を集計する
    kind_query = (
        Machine
        .select(
            Machine.kind,
            fn.COALESCE(
                fn.SUM(Record.payout - Record.investment), 0
            ).alias('total'),
            fn.COUNT(Record.id).alias('count')
        )
        .join(Record, JOIN.LEFT_OUTER)
        .group_by(Machine.kind)
    )

    for row in kind_query:
        kind_totals[row.kind] = int(row.total)
        kind_counts[row.kind] = int(row.count)

    # 戻り値を作成する
    return {
        'labels': [machine['name'] for machine in machines],
        'balances': [machine['total'] for machine in machines],
        'kind_labels': kind_labels,
        'kind_balances': [
            kind_totals[kind] for kind in kind_labels
        ],
        'kind_counts': [
            kind_counts[kind] for kind in kind_labels
        ],
        'machines': machines
    }
