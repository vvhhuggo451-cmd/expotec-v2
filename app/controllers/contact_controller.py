from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.controllers.auth_controller import login_required
from app.services.contact_validator import ValidationError


def create_contact_blueprint(contact_service):
    contacts = Blueprint("contacts", __name__)

    @contacts.route("/")
    @login_required
    def index():
        user_id = session["user_id"]
        group = request.args.get("grupo", "").strip() or None
        contact_list = contact_service.list_contacts(group, user_id)
        return render_template(
            "index.html",
            contatos=contact_list,
            grupo=group,
        )

    @contacts.route("/cadastrar", methods=["GET", "POST"])
    @login_required
    def cadastrar():
        user_id = session["user_id"]
        if request.method == "POST":
            try:
                contact_service.create_contact(
                    request.form.get("nome"),
                    request.form.get("telefone"),
                    request.form.get("email"),
                    request.form.get("grupo"),
                    user_id,
                )
                flash("Contato cadastrado com sucesso!", "sucesso")
                return redirect(url_for("contacts.index"))
            except ValidationError as error:
                flash(str(error), "erro")

        return render_template("cadastrar.html", grupos=contact_service.list_groups())

    @contacts.route("/buscar", methods=["GET", "POST"])
    @login_required
    def buscar():
        user_id = session["user_id"]
        resultados = []
        pesquisado = False
        termo = ""

        if request.method == "POST":
            termo = request.form.get("nome", "").strip()
            pesquisado = True
            try:
                resultados = contact_service.search_contacts(termo, user_id)
            except ValidationError as error:
                flash(str(error), "erro")

        return render_template(
            "buscar.html",
            contatos=resultados,
            pesquisado=pesquisado,
            termo=termo,
        )

    @contacts.route("/editar/<int:contact_id>", methods=["GET", "POST"])
    @login_required
    def editar(contact_id):
        user_id = session["user_id"]
        contact = contact_service.get_contact(contact_id, user_id)

        if contact is None:
            flash("Contato não encontrado.", "erro")
            return redirect(url_for("contacts.index"))

        if request.method == "POST":
            try:
                updated = contact_service.update_contact(
                    contact_id,
                    request.form.get("nome"),
                    request.form.get("telefone"),
                    request.form.get("email"),
                    request.form.get("grupo"),
                    user_id,
                )
                if not updated:
                    flash("Não foi possível atualizar o contato.", "erro")
                    return redirect(url_for("contacts.index"))

                flash("Contato atualizado com sucesso!", "sucesso")
                return redirect(url_for("contacts.index"))
            except ValidationError as error:
                flash(str(error), "erro")

        return render_template(
            "editar.html",
            contato=contact,
            grupos=contact_service.list_groups(),
        )

    @contacts.route("/remover/<int:contact_id>", methods=["POST"])
    @login_required
    def remover(contact_id):
        user_id = session["user_id"]
        if contact_service.delete_contact(contact_id, user_id):
            flash("Contato removido com sucesso.", "sucesso")
        else:
            flash("Contato não encontrado.", "erro")
        return redirect(url_for("contacts.index"))

    return contacts
