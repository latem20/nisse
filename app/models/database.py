import sqlite3
import os
from app.config import DB_PATH

def setup_database():
    """Crea la tabla en SQLite si no existe dentro de la carpeta data/."""
    # Asegura que el directorio data/ exista
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS raw_comments (
            id TEXT PRIMARY KEY,
            username TEXT,
            text TEXT,
            timestamp TEXT,
            processed INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    return conn