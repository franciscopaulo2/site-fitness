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
PERIODICIDADES = ["diario", "semanal", "quinzenal", "mensal"]
