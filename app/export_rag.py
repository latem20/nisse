import sqlite3
import pandas as pd
from app.config import DB_PATH

def exportar_para_anythingllm():
    conn = sqlite3.connect(DB_PATH)
    
    # Extraemos solo comentarios clasificados
    query = """
    SELECT id, sentiment, emotion, pdot_category, specific_topic, ubicacion, text, timestamp 
    FROM raw_comments 
    WHERE processed = 1 AND sentiment != 'REQUIERE_TRADUCCION'
    """
    df_comments = pd.read_sql_query(query, conn)
    conn.close()

    # Exportar CSV listo para AnythingLLM (Vector Database + bge-m3)
    df_comments.to_csv("data/comentarios_procesados.csv", index=False, encoding="utf-8")
    print(f"Exportados {len(df_comments)} registros a data/comentarios_procesados.csv")

if __name__ == "__main__":
    exportar_para_anythingllm()