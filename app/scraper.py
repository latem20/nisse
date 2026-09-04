import sys
import os

# Resuelve el ModuleNotFoundError agregando la raíz al path de Python
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import sqlite3
import hashlib
from apify_client import ApifyClient
from app.config import APIFY_TOKEN
from app.models.database import setup_database


def leer_fuentes_ig():
    ruta_fuentes = os.path.join(ROOT_DIR, "fuentes_ig.txt")
    if not os.path.exists(ruta_fuentes):
        print("Error: No se encontró el archivo fuentes_ig.txt")
        return []
    with open(ruta_fuentes, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def main():
    if not APIFY_TOKEN:
        print("Error: Configura APIFY_TOKEN en el archivo .env")
        return

    urls = leer_fuentes_ig()
    if not urls:
        print("Agrega URLs al archivo fuentes_ig.txt para continuar.")
        return

    print(f"Iniciando extracción en Instagram para {len(urls)} enlaces...")

    client = ApifyClient(APIFY_TOKEN)
    conn = setup_database()
    cursor = conn.cursor()

    # Asegurar que la columna platform exista en la base de datos
    try:
        cursor.execute("ALTER TABLE raw_comments ADD COLUMN platform TEXT DEFAULT 'IG'")
        conn.commit()
    except sqlite3.OperationalError:
        pass

    run_input = {
        "directUrls": urls,
        "resultsLimit": 150,
    }

    print("Ejecutando Actor de Instagram en Apify...")
    run = client.actor("apify/instagram-comment-scraper").call(
        run_input=run_input,
        memory_mbytes=512
    )

    print("Descargando dataset y guardando en la base de datos...")
    nuevos = 0
    dataset_id = getattr(run, "default_dataset_id", None) or run.get("defaultDatasetId")

    for item in client.dataset(dataset_id).iterate_items():
        text = item.get("text")
        if not text:
            continue

        comment_id = item.get("id")
        timestamp = item.get("timestamp")
        raw_username = item.get("ownerUsername") or "Usuario_IG"
        user_hash = hashlib.sha256(raw_username.encode('utf-8')).hexdigest()

        try:
            cursor.execute('''
                INSERT OR IGNORE INTO raw_comments (id, username, text, timestamp, platform)
                VALUES (?, ?, ?, ?, 'IG')
            ''', (comment_id, user_hash, text, timestamp))

            if cursor.rowcount > 0:
                nuevos += 1
        except sqlite3.Error:
            pass

    conn.commit()
    conn.close()
    print(f"Extracción finalizada. {nuevos} comentarios de Instagram inyectados a la tabla principal.")


if __name__ == "__main__":
    main()