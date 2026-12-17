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
    balance = fn.SUM(Record.payout - Record.investment)

    # 収支記録とユーザーを結合し、ユーザー×月ごとに収支を合計する
    month = fn.strftime('%Y-%m', Record.date)
    monthly_query = (Record
                     .select(User.id, User.name, month.alias('month'), balance.alias('total'))
                     .join(User)
                     .where(Record.date >= start)
                     .group_by(User.id, month)
                     .dicts())

    # 累計の出発点：12か月より前の収支の合計（ユーザーごと）
    before_query = (Record
                    .select(User.id, User.name, balance.alias('total'))
                    .join(User)
                    .where(Record.date < start)
                    .group_by(User.id)
                    .dicts())

    # {ユーザーID: {'name': 名前, 'before': 12か月より前の合計, 'totals': {月: 合計}}}
    users = {}
    for row in before_query:
        u = users.setdefault(row['id'], {'name': row['name'], 'before': 0, 'totals': {}})
        u['before'] = row['total']
    for row in monthly_query:
        u = users.setdefault(row['id'], {'name': row['name'], 'before': 0, 'totals': {}})
        u['totals'][row['month']] = row['total']

    datasets = []
    cumulative_datasets = []
    for user_id in sorted(users):
        u = users[user_id]
        # 記録がない月は 0 にして、ユーザー1人につき1本の線にする
        monthly = [u['totals'].get(m, 0) for m in months]

        # 月ごとに足していき、その月までの累計にする
        running = u['before']
        cumulative = []
        for value in monthly:
            running += value
            cumulative.append(running)

        datasets.append({'label': u['name'], 'data': monthly})
        cumulative_datasets.append({'label': u['name'], 'data': cumulative})

    return {
        'labels': months,
        'datasets': datasets,
        'cumulative_datasets': cumulative_datasets,
    }
