# Portal Saúde & Bem-Estar

Monólito Flask + Jinja2 + Firebase Firestore.

## Rodar localmente
```
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # edite SECRET_KEY, ADMIN_EMAIL e as credenciais do Firebase
python app.py
```
Sem credenciais do Firebase o app usa um banco local JSON (`instance/localdb.json`) só para desenvolvimento.
Com `FIREBASE_CREDENTIALS_JSON` (ou `FIREBASE_CREDENTIALS_FILE`) ele grava no Firestore.

Quem se cadastrar com o e-mail definido em `ADMIN_EMAIL` vira admin.

## Deploy (Render)
Build: `pip install -r requirements.txt` · Start: `gunicorn app:app`
Variáveis: `SECRET_KEY`, `FIREBASE_CREDENTIALS_JSON`, `ADMIN_EMAIL`.
Disco efêmero: fotos somem em reinícios no plano gratuito (o `<img>` usa fallback `default_avatar.png`).
