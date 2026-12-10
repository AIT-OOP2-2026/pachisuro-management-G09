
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

    # POSTで送られてきたデータは登録
    if request.method == 'POST':
        name = request.form['name']
        kind = request.form['kind']
        Machine.create(name=name, kind=kind)
        return redirect(url_for('machine.list'))

    return render_template('machine_add.html')


@machine_bp.route('/edit/<int:machine_id>', methods=['GET', 'POST'])
def edit(machine_id):
    machine = Machine.get_or_none(Machine.id == machine_id)
    if not machine:
        return redirect(url_for('machine.list'))

    if request.method == 'POST':
        machine.name = request.form['name']
        machine.kind = request.form['kind']
        machine.save()
        return redirect(url_for('machine.list'))

    return render_template('machine_edit.html', machine=machine)
