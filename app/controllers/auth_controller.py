from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


class AuthError(ValueError):
    pass


def login_required(view):
    @wraps(view)
    def protected_view(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)

    return protected_view


def create_auth_blueprint(user_repository):
    auth = Blueprint("auth", __name__)

    @auth.route("/login", methods=["GET", "POST"])
    def login():
        if "user_id" in session:
            return redirect(url_for("contacts.index"))

        if request.method == "POST":
            email = (request.form.get("email") or "").strip()
            password = request.form.get("senha") or ""
            user = user_repository.find_by_email(email)

            if user is None or not check_password_hash(user.password_hash, password):
                flash("E-mail ou senha inválidos.", "erro")
            else:
                session.clear()
                session["user_id"] = user.id
                session["user_name"] = user.name
                return redirect(url_for("contacts.index"))

        return render_template("login.html")

    @auth.route("/cadastrar-conta", methods=["GET", "POST"])
    def register():
        if "user_id" in session:
            return redirect(url_for("contacts.index"))

        if request.method == "POST":
            name = (request.form.get("nome") or "").strip()
            email = (request.form.get("email") or "").strip()
            password = request.form.get("senha") or ""
            password_confirmation = request.form.get("confirmar_senha") or ""

            try:
                if not name or not email or not password:
                    raise AuthError("Preencha todos os campos.")
                if "@" not in email or "." not in email:
                    raise AuthError("Informe um e-mail válido.")
                if len(password) < 6:
                    raise AuthError("A senha deve ter pelo menos 6 caracteres.")
                if password != password_confirmation:
                    raise AuthError("As senhas não conferem.")
                if user_repository.find_by_email(email) is not None:
                    raise AuthError("Já existe uma conta com este e-mail.")

                password_hash = generate_password_hash(password)
                user = user_repository.create(name, email, password_hash)
                session.clear()
                session["user_id"] = user.id
                session["user_name"] = user.name
                flash("Conta criada com sucesso!", "sucesso")
                return redirect(url_for("contacts.index"))
            except AuthError as error:
                flash(str(error), "erro")

        return render_template("register.html")

    @auth.route("/logout", methods=["POST"])
    def logout():
        session.clear()
        flash("Você saiu da sua conta.", "sucesso")
        return redirect(url_for("auth.login"))

    return auth
