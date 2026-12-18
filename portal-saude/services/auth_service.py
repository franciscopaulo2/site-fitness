import uuid
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from config.firebase_config import get_db
from config.settings import (
    ADMIN_EMAIL,
    ADMIN_PASSWORD,
    ADMIN_NAME,
    ADDITIONAL_ADMIN_EMAILS,
)

COL = "usuarios"


def _agora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def publico(u):
    """Remove senha_hash antes de enviar aos templates."""
    if not u:
        return None
    return {k: v for k, v in u.items() if k != "senha_hash"}


def buscar_por_email(email):
    email = email.strip().lower()
    for doc in get_db().collection(COL).where("email", "==", email).stream():
        return doc.to_dict()
    return None


def buscar_por_id(user_id):
    d = get_db().collection(COL).document(user_id).get()
    return d.to_dict() if d.exists else None


def listar_usuarios():
    return sorted((d.to_dict() for d in get_db().collection(COL).stream()),
                  key=lambda u: u.get("data_cadastro", ""))


def garantir_administrador():
    """Cria ou atualiza a única conta administrativa definida pelas variáveis de ambiente."""
    contas = []
    if ADMIN_EMAIL:
        contas.append((ADMIN_EMAIL, ADMIN_NAME))
    contas.extend((email, "Maykol") for email in ADDITIONAL_ADMIN_EMAILS)

    if not ADMIN_PASSWORD:
        return None

    resultado = None
    for email, nome in contas:
        u = buscar_por_email(email)
        campos = {
            "nome": nome,
            "email": email,
            "role": "admin",
            "funcao": "admin",
            "ativo": True,
            "excluido": False,
            "foto_perfil": u.get("foto_perfil", "images/default_avatar.png") if u else "images/default_avatar.png",
            "senha_hash": generate_password_hash(ADMIN_PASSWORD, method="pbkdf2:sha256"),
        }

        if u:
            resultado = atualizar(u["user_id"], **campos)
            continue

        user_id = "usr-" + uuid.uuid4().hex[:8]
        u = {
            "user_id": user_id,
            "id": user_id,
            "nome": nome,
            "email": email,
            "idade": 1,
            "sexo": 1,
            "altura": 1.70,
            "data_cadastro": _agora(),
            **campos,
        }
        get_db().collection(COL).document(user_id).set(u)
        resultado = u
    return resultado


def cadastrar(nome, email, idade, sexo, altura, senha):
    email = email.strip().lower()
    if buscar_por_email(email):
        raise ValueError("Já existe uma conta com este e-mail.")
    user_id = "usr-" + uuid.uuid4().hex[:8]
    usuario = {
        "user_id": user_id,
        "id": user_id,
        "nome": nome.strip(),
        "email": email,
        "senha_hash": generate_password_hash(senha, method="pbkdf2:sha256"),
        "idade": idade,
        "sexo": sexo,
        "altura": altura,
        "foto_perfil": "images/default_avatar.png",
        "role": "admin" if ADMIN_EMAIL and email == ADMIN_EMAIL else "user",
        "funcao": "admin" if ADMIN_EMAIL and email == ADMIN_EMAIL else "comum",
        "data_cadastro": _agora(),
        "ativo": True,
        "excluido": False,
    }
    get_db().collection(COL).document(user_id).set(usuario)
    return usuario


def autenticar(email, senha):
    """Retorna o usuário se credenciais válidas e conta ativa; senão None."""
    u = buscar_por_email(email)
    ativo = u.get("ativo", not u.get("excluido", True)) if u else False
    excluido = u.get("excluido", not ativo) if u else True
    if u and ativo and not excluido and check_password_hash(u["senha_hash"], senha):
        return u
    return None


def atualizar(user_id, **campos):
    nova_senha = campos.pop("senha", None)
    if nova_senha:
        campos["senha_hash"] = generate_password_hash(nova_senha, method="pbkdf2:sha256")
    get_db().collection(COL).document(user_id).update(campos)
    return buscar_por_id(user_id)
