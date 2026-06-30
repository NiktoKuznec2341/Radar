import os
from pathlib import Path
from dotenv import load_dotenv

# 1. Явный путь к файлу
BASE_DIR = Path(__file__).resolve().parent.parent  # Добавили .parent, чтобы выйти в корень Radar/
dotenv_path = BASE_DIR / ".env"

# 2. Загрузка
if dotenv_path.exists():
    load_dotenv(dotenv_path=dotenv_path, override=True)
else:
    print(f"⚠️ ОШИБКА: Файл .env не найден по пути: {dotenv_path}")

# 3. Ключ
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    print("❌ ВНИМАНИЕ: GEMINI_API_KEY не загружен!")
else:
    print(f"✅ Ключ успешно загружен (длина: {len(GEMINI_API_KEY)})")

# ==========================================
# GITHUB API
# ==========================================
GITHUB_API = "https://api.github.com/search/repositories"

SEARCH_QUERY = (
    "AI OR LLM OR GPT OR Agent OR RAG "
    "language:Python "
    "created:>2024-01-01"
)

PER_PAGE = 100
REQUEST_TIMEOUT = 20

# ==========================================
# FILTERS & PATHS
# ==========================================
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
PROJECTS_FILE = DATA_DIR / "projects.json"

MIN_STARS = 30
MAX_DAYS_WITHOUT_UPDATE = 30
ALLOWED_LANGUAGES = {"Python", "TypeScript", "JavaScript", "Go", "Rust"}
JSON_INDENT = 4

# ==========================
# VIDEO SETTINGS
# ==========================

VIDEOS_PER_RUN = 1