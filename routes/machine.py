
from flask import Blueprint, render_template, request, redirect, url_for
from models import Machine

# Blueprintの作成
machine_bp = Blueprint('machine', __name__, url_prefix='/machines')


@machine_bp.route('/')
def list():
    machines = Machine.select()
    return render_template('machine_list.html', title='機種一覧', items=machines)


@machine_bp.route('/add', methods=['GET', 'POST'])
def add():
    error = None
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        kind = request.form.get('kind', '')
        if not name:
            error = '機種名を入力してください。'
        elif kind not in dict(Machine.KIND_CHOICES):
            error = '種別を正しく選択してください。'
        elif Machine.get_or_none(Machine.name == name):
            error = '同じ機種名がすでに登録されています。'
        else:
            Machine.create(name=name, kind=kind)
            return redirect(url_for('machine.list'))

    return render_template('machine_add.html', error=error)


@machine_bp.route('/edit/<int:machine_id>', methods=['GET', 'POST'])
def edit(machine_id):
    machine = Machine.get_or_none(Machine.id == machine_id)
    if not machine:
        return redirect(url_for('machine.list'))

    error = None
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        kind = request.form.get('kind', '')
        if not name:
            error = '機種名を入力してください。'
        elif kind not in dict(Machine.KIND_CHOICES):
            error = '種別を正しく選択してください。'
        elif Machine.get_or_none((Machine.name == name) & (Machine.id != machine.id)):
            error = '同じ機種名がすでに登録されています。'
        else:
            machine.name, machine.kind = name, kind
            machine.save()
            return redirect(url_for('machine.list'))

    return render_template('machine_edit.html', machine=machine, error=error)
