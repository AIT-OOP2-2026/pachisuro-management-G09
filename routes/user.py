from flask import Blueprint, render_template, request, redirect, url_for
from models import User

# Blueprintの作成
user_bp = Blueprint("user", __name__, url_prefix="/users")


@user_bp.route("/")
def list():
    users = User.select()
    return render_template("user_list.html", title="ユーザー一覧", items=users)


@user_bp.route("/add", methods=["GET", "POST"])
def add():
    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            error = "名前を入力してください。"
        else:
            User.create(name=name)
            return redirect(url_for("user.list"))

    return render_template("user_add.html", error=error)


@user_bp.route("/edit/<int:user_id>", methods=["GET", "POST"])
def edit(user_id):
    user = User.get_or_none(User.id == user_id)
    if not user:
        return redirect(url_for("user.list"))

    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if not name:
            error = "名前を入力してください。"
        else:
            user.name = name
            user.save()
            return redirect(url_for("user.list"))

    return render_template("user_edit.html", user=user, error=error)
