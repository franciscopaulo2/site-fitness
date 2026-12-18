import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SECRET_KEY = os.getenv("SECRET_KEY", "dev-inseguro-troque-no-env")
UPLOAD_BASE_DIR = os.path.join(BASE_DIR, "static", "uploads", "evolucao")
UPLOAD_URL_PREFIX = "uploads/evolucao"  # caminho relativo a static/
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB por requisição
ADMIN_EMAIL = (os.getenv("ADMIN_EMAIL") or "").strip().lower()
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
ADMIN_NAME = os.getenv("ADMIN_NAME", "Francisco Paulo").strip() or "Francisco Paulo"
ADDITIONAL_ADMIN_EMAILS = [
    email.strip().lower()
    for email in (os.getenv("ADDITIONAL_ADMIN_EMAILS") or "").split(",")
    if email.strip()
]
PERIODICIDADES = ["diario", "semanal", "quinzenal", "mensal"]
