import secrets

from flask import Flask, abort, render_template, request, session

from config import settings
from routes.admin_routes import admin_bp
from routes.auth_routes import auth_bp
from routes.public_routes import public_bp
from routes.user_routes import user_bp
from services import auth_service


def create_app():
    app = Flask(__name__)
    app.secret_key = settings.SECRET_KEY
    app.config["MAX_CONTENT_LENGTH"] = settings.MAX_CONTENT_LENGTH
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    auth_service.garantir_administrador()

    for bp in (public_bp, auth_bp, user_bp, admin_bp):
        app.register_blueprint(bp)

    @app.before_request
    def proteger_csrf():
        """Token CSRF simples na sessão, exigido em todo POST."""
        if request.method == "POST":
            enviado = request.form.get("csrf_token", "")
            esperado = session.get("csrf_token", "")
            if not esperado or not secrets.compare_digest(enviado, esperado):
                abort(400)

    @app.context_processor
    def contexto():
        if "csrf_token" not in session:
            session["csrf_token"] = secrets.token_hex(16)
        return {
            "csrf_token": session["csrf_token"],
            "usuario_sessao": {k: session.get(k) for k in ("user_id", "nome", "email", "role", "funcao")}
            if session.get("user_id") else None,
        }

    @app.errorhandler(401)
    def nao_autenticado(_):
        return render_template("erro.html", codigo=401, msg="Você precisa entrar para acessar esta página."), 401

    @app.errorhandler(403)
    def proibido(_):
        return render_template("erro.html", codigo=403, msg="Acesso restrito a administradores."), 403

    @app.errorhandler(400)
    def requisicao_ruim(_):
        return render_template("erro.html", codigo=400, msg="Requisição inválida ou sessão expirada. Recarregue a página."), 400

    @app.errorhandler(404)
    def nao_encontrado(_):
        return render_template("erro.html", codigo=404, msg="Página não encontrada."), 404

    @app.errorhandler(413)
    def grande(_):
        return render_template("erro.html", codigo=413, msg="Arquivo muito grande (máx. 8 MB)."), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
