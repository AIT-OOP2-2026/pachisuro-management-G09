from datetime import date
from peewee import fn
from models import Record, User


def last_12_months(today=None):
    
    today = today or date.today()
    months = []
    y, m = today.year, today.month
    for _ in range(12):
        months.append(f'{y:04d}-{m:02d}')
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return list(reversed(months))


def monthly_balance_by_user(today=None):
    
    
    months = last_12_months(today)
    start = date.fromisoformat(months[0] + '-01')

    month = fn.strftime('%Y-%m', Record.date)
    # 収支記録とユーザーを結合し、ユーザー×月ごとに収支を合計する
    query = (Record
             .select(User.id, User.name,
                     month.alias('month'),
                     fn.SUM(Record.payout - Record.investment).alias('total'))
             .join(User)
             .where(Record.date >= start)
             .group_by(User.id, month)
             .order_by(User.id)
             .dicts())

    # {ユーザーID: {'name': 名前, 'totals': {月: 合計}}} にまとめる
    users = {}
    for row in query:
        u = users.setdefault(row['id'], {'name': row['name'], 'totals': {}})
        u['totals'][row['month']] = row['total']

    # 記録がない月は 0 にして、ユーザー1人につき1本の線にする
    datasets = [
        {'label': u['name'], 'data': [u['totals'].get(m, 0) for m in months]}
        for u in users.values()
    ]
    return {'labels': months, 'datasets': datasets}
