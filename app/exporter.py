import pandas as pd
import sqlite3
from app.config import DB_PATH

def exportar_datos():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM raw_comments WHERE processed = 1", conn)
    conn.close()

    if df.empty:
        print("No hay datos procesados para exportar.")
        return

    # Limpieza básica de columnas para exportación
    cols_deseadas = ['id', 'timestamp', 'username', 'text', 'sentiment', 'emotion', 'pdot_category', 'specific_topic', 'ubicacion']
    cols_existentes = [c for c in cols_deseadas if c in df.columns]
    
    df_export = df[cols_existentes]
    
    csv_file = "comentarios_analizados_riobamba.csv"
    df_export.to_csv(csv_file, index=False, encoding='utf-8-sig')
    print(f"Archivo exportado con éxito: {csv_file} ({len(df_export)} filas)")

if __name__ == "__main__":
    exportar_datos()