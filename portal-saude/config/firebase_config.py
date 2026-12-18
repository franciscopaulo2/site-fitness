"""Inicializa o Firestore (firebase-admin). Sem credenciais, cai no banco local JSON (só dev/testes)."""
import json
import os

from config.settings import BASE_DIR

_db = None
usando_firestore = False


def get_db():
    global _db, usando_firestore
    if _db is not None:
        return _db

    cred_json = os.getenv("FIREBASE_CREDENTIALS_JSON")
    cred_file = os.getenv("FIREBASE_CREDENTIALS_FILE")
    if cred_json or (cred_file and os.path.exists(cred_file)):
        import firebase_admin
        from firebase_admin import credentials, firestore

        if not firebase_admin._apps:
            if cred_json:
                cred = credentials.Certificate(json.loads(cred_json))
            else:
                cred = credentials.Certificate(cred_file)
            firebase_admin.initialize_app(cred)
        _db = firestore.client()
        usando_firestore = True
    else:
        from config.local_db import LocalDB

        _db = LocalDB(os.path.join(BASE_DIR, "instance", "localdb.json"))
    return _db
