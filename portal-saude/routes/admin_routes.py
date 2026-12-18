from flask import Blueprint, abort, flash, redirect, render_template, session, url_for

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
        auth_service.atualizar(user_id, role="user" if u["role"] == "admin" else "admin")
    return redirect(url_for("admin.dashboard"))


@admin_bp.post("/usuario/<user_id>/ativo")
@admin_required
def alternar_ativo(user_id):
    u = _alvo(user_id)
    if u:
        auth_service.atualizar(user_id, ativo=not u["ativo"])
    return redirect(url_for("admin.dashboard"))
