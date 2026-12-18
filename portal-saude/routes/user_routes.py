import os
from datetime import datetime

from flask import (Blueprint, abort, flash, redirect, render_template, request,
                   session, url_for)

from config import settings
from services import auth_service, saude_service as saude, tracking_service as tracking
from utils.decorators import login_required

user_bp = Blueprint("user", __name__)


def _validar_imagem(foto, ext):
    """Valida extensão e assinatura básica dos formatos de imagem permitidos."""
    assinatura = foto.read(16)
    foto.stream.seek(0)
    if ext in ("jpg", "jpeg") and assinatura.startswith(b"\xff\xd8\xff"):
        return True
    if ext == "png" and assinatura.startswith(b"\x89PNG\r\n\x1a\n"):
        return True
    if ext == "webp" and assinatura.startswith(b"RIFF") and assinatura[8:12] == b"WEBP":
        return True
    return False


def _usuario():
    u = auth_service.buscar_por_id(session["user_id"])
    ativo = u.get("ativo", not u.get("excluido", True)) if u else False
    if not u or not ativo or u.get("excluido", False):
        session.clear()
        abort(401)
    return u


@user_bp.get("/dashboard")
@login_required
def dashboard():
    u = _usuario()
    historico = tracking.listar_historico(u["user_id"])
    metas = tracking.listar_metas(u["user_id"])
    grafico = {
        "registros": [{"data": r["data_registro"][:10], "peso": r["peso"],
                       "gordura": r["percentual_gordura"], "periodicidade": r["periodicidade"]}
                      for r in historico],
        "metas": [{"titulo": m["titulo"], "valor": m["valor_alvo"], "tipo": m.get("tipo", "gordura")}
                  for m in metas if not m["concluida"]],
    }
    return render_template("dashboard.html", usuario=auth_service.publico(u),
                           historico=list(reversed(historico)), metas=metas, grafico=grafico,
                           periodicidades=settings.PERIODICIDADES)


@user_bp.post("/historico/novo")
@login_required
def novo_historico():
    u = _usuario()
    f = request.form
    foto = request.files.get("foto")
    try:
        peso = float(f["peso"].replace(",", "."))
        periodicidade = f["periodicidade"]
        if not (20 <= peso <= 500) or periodicidade not in settings.PERIODICIDADES:
            raise ValueError
    except (KeyError, ValueError):
        flash("Informe um peso válido e a periodicidade.", "erro")
        return redirect(url_for("user.dashboard"))
    if not foto or not foto.filename:
        flash("A foto corporal é obrigatória em cada medição.", "erro")
        return redirect(url_for("user.dashboard"))
    ext = foto.filename.rsplit(".", 1)[-1].lower() if "." in foto.filename else ""
    if ext not in settings.ALLOWED_EXTENSIONS:
        flash("Formato inválido. Use .jpg, .jpeg, .png ou .webp.", "erro")
        return redirect(url_for("user.dashboard"))
    if not _validar_imagem(foto, ext):
        flash("O arquivo enviado não é uma imagem válida.", "erro")
        return redirect(url_for("user.dashboard"))

    # 1) id único do registro  2) pasta do usuário  3) salva como <historico_id>.<ext>
    user_id = u["user_id"]
    historico_id = tracking.novo_historico_id(user_id)
    pasta_usuario = os.path.join(settings.UPLOAD_BASE_DIR, user_id)
    os.makedirs(pasta_usuario, exist_ok=True)
    caminho_fisico = os.path.join(pasta_usuario, f"{historico_id}.{ext}")
    foto.save(caminho_fisico)
    url_relativa = f"{settings.UPLOAD_URL_PREFIX}/{user_id}/{historico_id}.{ext}"

    analise = saude.analisar(peso, u["altura"], u["idade"], u["sexo"])
    tracking.salvar_medida({
        "historico_id": historico_id,
        "user_id": user_id,
        "peso": peso,
        "altura": u["altura"],
        "imc": analise["imc"],
        "classificacao_imc": analise["classificacao_imc"],
        "percentual_gordura": analise["percentual_gordura"],
        "classificacao_gordura": analise["classificacao_gordura"],
        "periodicidade": periodicidade,
        "url_foto": url_relativa,
        "observacoes": f.get("observacoes", "").strip(),
        "data_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    })
    flash("Medição registrada!", "ok")
    return redirect(url_for("user.dashboard"))


@user_bp.post("/metas")
@login_required
def nova_meta():
    f = request.form
    try:
        valor = float(f["valor_alvo"].replace(",", "."))
        titulo = f["titulo"].strip()
        tipo = f.get("tipo", "gordura")
        if not titulo or tipo not in ("gordura", "peso"):
            raise ValueError
    except (KeyError, ValueError):
        flash("Informe título e valor alvo válidos.", "erro")
        return redirect(url_for("user.dashboard"))
    tracking.criar_meta(session["user_id"], titulo, valor, f.get("prazo", ""), tipo)
    flash("Meta cadastrada!", "ok")
    return redirect(url_for("user.dashboard"))


@user_bp.post("/metas/<meta_id>/alternar")
@login_required
def alternar_meta(meta_id):
    if not tracking.alternar_meta(session["user_id"], meta_id):
        abort(404)
    return redirect(url_for("user.dashboard"))


@user_bp.route("/perfil", methods=["GET", "POST"])
@login_required
def perfil():
    u = _usuario()
    if request.method == "POST":
        f = request.form
        try:
            campos = {"nome": f["nome"].strip(), "idade": int(f["idade"]), "sexo": int(f["sexo"]),
                      "altura": float(f["altura"].replace(",", "."))}
            if campos["altura"] > 3:
                campos["altura"] /= 100
            if not campos["nome"] or not (1 <= campos["idade"] <= 120) or campos["sexo"] not in (0, 1) \
                    or not (0.5 <= campos["altura"] <= 2.5):
                raise ValueError
            nova = f.get("senha", "")
            if nova:
                if len(nova) < 6:
                    flash("A nova senha deve ter ao menos 6 caracteres.", "erro")
                    return redirect(url_for("user.perfil"))
                campos["senha"] = nova
        except (KeyError, ValueError):
            flash("Dados inválidos.", "erro")
            return redirect(url_for("user.perfil"))
        u = auth_service.atualizar(u["user_id"], **campos)
        session["nome"] = u["nome"]
        flash("Perfil atualizado.", "ok")
        return redirect(url_for("user.perfil"))
    return render_template("profile.html", usuario=auth_service.publico(u))


@user_bp.post("/perfil/desativar")
@login_required
def desativar():
    auth_service.atualizar(session["user_id"], ativo=False, excluido=True)  # soft delete
    session.clear()
    flash("Conta desativada.", "ok")
    return redirect(url_for("public.index"))
