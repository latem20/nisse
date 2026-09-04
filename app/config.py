import os
from dotenv import load_dotenv

# Carga las variables del archivo .env
load_dotenv()

APIFY_TOKEN = os.getenv("APIFY_TOKEN")
TARGET_POST_URL = os.getenv("TARGET_POST_URL")

# Ruta absoluta hacia la base de datos ubicada en la raíz del proyecto
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "social_listening.db")