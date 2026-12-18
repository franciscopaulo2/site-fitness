from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from services import auth_service, tracking_service as tracking
from utils.decorators import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.get("/dashboard")
@admin_required
def dashboard():
    usuarios = [auth_service.publico(u) for u in auth_service.listar_usuarios()]
    stats = {
        "total": len(usuarios),
        "ativos": sum(1 for u in usuarios if u["ativo"]),
        "admins": sum(1 for u in usuarios if u["role"] == "admin"),
        "medicoes": tracking.contar_historico(),
        "metas": tracking.contar_metas(),
    }
    return render_template("admin_dashboard.html", usuarios=usuarios, stats=stats)


def _alvo(user_id):
    if user_id == session["user_id"]:
        flash("Você não pode alterar a sua própria conta por aqui.", "erro")
        return None
    u = auth_service.buscar_por_id(user_id)
    if not u:
        abort(404)
    return u


@admin_bp.post("/usuario/<user_id>/role")
@admin_required
def alternar_role(user_id):
    u = _alvo(user_id)
    if u:
        novo_admin = u.get("role", "user") != "admin"
        auth_service.atualizar(
            user_id,
            role="admin" if novo_admin else "user",
            funcao="admin" if novo_admin else "comum",
        )
    return redirect(url_for("admin.dashboard"))


@admin_bp.post("/usuario/<user_id>/ativo")
@admin_required
def alternar_ativo(user_id):
    u = _alvo(user_id)
    if u:
        novo_ativo = not u.get("ativo", not u.get("excluido", False))
        auth_service.atualizar(user_id, ativo=novo_ativo, excluido=not novo_ativo)
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/usuario/<user_id>/editar", methods=["GET", "POST"])
@admin_required
def editar_usuario(user_id):
    u = _alvo(user_id)
    if not u:
        return redirect(url_for("admin.dashboard"))
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        nova_senha = request.form.get("senha", "")
        if not nome or "@" not in email:
            flash("Informe nome e e-mail válidos.", "erro")
            return redirect(url_for("admin.editar_usuario", user_id=user_id))
        if nova_senha and len(nova_senha) < 6:
            flash("A nova senha deve ter ao menos 6 caracteres.", "erro")
            return redirect(url_for("admin.editar_usuario", user_id=user_id))
        campos = {"nome": nome, "email": email}
        if nova_senha:
            campos["senha"] = nova_senha
        auth_service.atualizar(user_id, **campos)
        flash("Usuário atualizado.", "ok")
        return redirect(url_for("admin.dashboard"))
    return render_template("editar_usuario.html", alvo=auth_service.publico(u))
