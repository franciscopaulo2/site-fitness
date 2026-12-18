from functools import wraps

from flask import abort, session


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            abort(401)  # o handler 401 mostra a página com link para /login
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            abort(401)
        if session.get("role") != "admin" and session.get("funcao") != "admin":
            abort(403)
        return f(*args, **kwargs)
    return wrapper
