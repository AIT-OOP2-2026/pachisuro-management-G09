from flask import Blueprint, render_template, request, redirect, url_for
from models import Record, User, Machine
from datetime import date

# Blueprintの作成
record_bp = Blueprint('record', __name__, url_prefix='/records')


def validate(form):
    """フォームの値をチェックして、(データ, エラーのリスト) を返す"""
    errors = []
    data = {
        'user': form.get('user_id'),
        'machine': form.get('machine_id'),
        'date': form.get('date'),
    }

    if not data['user']:
        errors.append('ユーザーを選択してください。')
    if not data['machine']:
        errors.append('機種を選択してください。')

    # 日付は必須、正しい形式（YYYY-MM-DD）か
    try:
        data['date'] = date.fromisoformat(data['date'])
    except (TypeError, ValueError):
        errors.append('日付を正しく入力してください。')

    # 金額は0以上の整数
    for key, label in [('investment', '投資額'), ('payout', '回収額')]:
        try:
            value = int(form.get(key, ''))
            if value < 0:
                raise ValueError
            data[key] = value
        except ValueError:
            errors.append(f'{label}は0以上の整数で入力してください。')

    return data, errors


@record_bp.route('/')
def list():
    # 日付の新しい順に表示
    records = Record.select().order_by(Record.date.desc(), Record.id.desc())
    total = sum(r.balance for r in records)
    return render_template('record_list.html', title='収支記録一覧', items=records, total=total)


@record_bp.route('/add', methods=['GET', 'POST'])
def add():
    errors = []
    form = {}

    if request.method == 'POST':
        form = request.form
        data, errors = validate(form)
        if not errors:
            Record.create(**data)
            return redirect(url_for('record.list'))

    users = User.select()
    machines = Machine.select()
    return render_template('record_add.html', users=users, machines=machines,
                           errors=errors, form=form, today=date.today().isoformat())


@record_bp.route('/edit/<int:record_id>', methods=['GET', 'POST'])
def edit(record_id):
    record = Record.get_or_none(Record.id == record_id)
    if not record:
        return redirect(url_for('record.list'))

    errors = []
    if request.method == 'POST':
        data, errors = validate(request.form)
        if not errors:
            record.user = data['user']
            record.machine = data['machine']
            record.date = data['date']
            record.investment = data['investment']
            record.payout = data['payout']
            record.save()
            return redirect(url_for('record.list'))

    users = User.select()
    machines = Machine.select()
    return render_template('record_edit.html', record=record, users=users,
                           machines=machines, errors=errors)