from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from services import auth_service
from config.settings import ADMIN_EMAIL, ADDITIONAL_ADMIN_EMAILS

auth_bp = Blueprint("auth", __name__)


def iniciar_sessao(u):
    session.clear()
    session.update(
        user_id=u["user_id"],
        nome=u["nome"],
        email=u["email"],
        role=u.get("role", "admin" if u.get("funcao") == "admin" else "user"),
        funcao=u.get("funcao", "admin" if u.get("role") == "admin" else "comum"),
    )


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        u = auth_service.autenticar(email, request.form.get("senha", ""))
        if u:
            iniciar_sessao(u)
            return redirect(url_for("user.dashboard"))
        flash("E-mail ou senha inválidos, ou conta desativada.", "erro")
        return render_template("login.html", email=email), 401  # e-mail continua preenchido
    return render_template("login.html", email="")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    dados = request.form
    if request.method == "POST":
        try:
            nome, email = dados["nome"].strip(), dados["email"].strip()
            administradores = set(ADDITIONAL_ADMIN_EMAILS)
            if ADMIN_EMAIL:
                administradores.add(ADMIN_EMAIL)
            if email.lower() in administradores:
                flash("Esta conta é administrativa. Use o login com a senha definida pelo administrador.", "erro")
                return redirect(url_for("auth.login"))
            idade, sexo = int(dados["idade"]), int(dados["sexo"])
            altura = float(dados["altura"].replace(",", "."))
            if altura > 3:
                altura /= 100
            senha = dados["senha"]
            if not nome or "@" not in email or not (1 <= idade <= 120) or sexo not in (0, 1) \
                    or not (0.5 <= altura <= 2.5):
                raise ValueError("Confira os dados informados.")
            if len(senha) < 6:
                raise ValueError("A senha deve ter ao menos 6 caracteres.")
            u = auth_service.cadastrar(nome, email, idade, sexo, altura, senha)
        except KeyError:
            flash("Preencha todos os campos.", "erro")
        except ValueError as e:
            flash(str(e) if str(e) else "Confira os dados informados.", "erro")
        else:
            iniciar_sessao(u)
            flash("Conta criada com sucesso!", "ok")
            return redirect(url_for("user.dashboard"))
        return render_template("register.html", form=dados), 400
    return render_template("register.html", form={})


@auth_bp.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("public.index"))
