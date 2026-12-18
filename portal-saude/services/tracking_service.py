"""Operações nas coleções 'historico_medidas' e 'metas'.

Consultas usam apenas .where('user_id', '==', ...) e ordenam em Python
(evita índice composto no Firestore).
"""
import uuid
from datetime import datetime

from config.firebase_config import get_db

HIST = "historico_medidas"
METAS = "metas"


def _agora():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def novo_historico_id(user_id):
    """Gera um identificador único e seguro para cada medição."""
    slug = "".join(c if c.isalnum() or c in "-_" else "_" for c in user_id)
    momento = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"hist_{slug}_{momento}_{uuid.uuid4().hex[:8]}"


def salvar_medida(registro):
    get_db().collection(HIST).document(registro["historico_id"]).set(registro)


def listar_historico(user_id):
    regs = [d.to_dict() for d in get_db().collection(HIST).where("user_id", "==", user_id).stream()]
    return sorted(regs, key=lambda x: x["data_registro"])


def contar_historico():
    return sum(1 for _ in get_db().collection(HIST).stream())


def criar_meta(user_id, titulo, valor_alvo, prazo, tipo="gordura"):
    meta_id = "meta_" + uuid.uuid4().hex[:8]
    meta = {
        "meta_id": meta_id,
        "user_id": user_id,
        "titulo": titulo.strip(),
        "valor_alvo": valor_alvo,
        "tipo": tipo,  # 'gordura' ou 'peso': indica em qual eixo do gráfico a meta aparece
        "prazo": prazo,
        "concluida": False,
        "data_criacao": _agora(),
    }
    get_db().collection(METAS).document(meta_id).set(meta)
    return meta


def listar_metas(user_id):
    metas = [d.to_dict() for d in get_db().collection(METAS).where("user_id", "==", user_id).stream()]
    return sorted(metas, key=lambda m: m["data_criacao"])


def alternar_meta(user_id, meta_id):
    ref = get_db().collection(METAS).document(meta_id)
    snap = ref.get()
    if not snap.exists or snap.to_dict()["user_id"] != user_id:
        return False
    ref.update({"concluida": not snap.to_dict()["concluida"]})
    return True


def contar_metas():
    return sum(1 for _ in get_db().collection(METAS).stream())
