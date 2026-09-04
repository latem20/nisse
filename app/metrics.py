import sqlite3
import json
from collections import Counter
from app.config import DB_PATH

def generar_reporte():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT sentiment, emotion, pdot_category, specific_topic, ubicacion 
        FROM raw_comments 
        WHERE processed = 1
    """)
    filas = cursor.fetchall()
    conn.close()

    total = len(filas)
    if total == 0:
        print("No hay registros procesados para analizar.")
        return

    sentimientos = Counter(r[0] for r in filas)
    emociones = Counter(r[1] for r in filas)
    pdot = Counter(r[2] for r in filas)
    temas = Counter(r[3] for r in filas)
    ubicaciones = Counter(r[4] for r in filas)

    reporte_dict = {
        "total_analizados": total,
        "distribucion_sentimiento": dict(sentimientos),
        "top_emociones": dict(emociones.most_common(5)),
        "categorias_pdot": dict(pdot),
        "temas_frecuentes": dict(temas.most_common(5)),
        "ubicaciones_detectadas": dict(ubicaciones.most_common(5))
    }

    # Mostrar en consola con formato limpio
    print("\n" + "="*45)
    print(" 📊 METRICAS SOCIOPOLÍTICAS - RIOBAMBA")
    print("="*45)
    print(f"Total procesados: {total}")
    
    print("\n--- Sentimiento ---")
    for k, v in sentimientos.items():
        pct = (v / total) * 100
        print(f"  • {k}: {v} ({pct:.1f}%)")

    print("\n--- Emociones Top 5 ---")
    for k, v in emociones.most_common(5):
        print(f"  • {k}: {v}")

    print("\n--- Categorías PDOT ---")
    for k, v in pdot.items():
        print(f"  • {k}: {v}")

    print("\n--- Ubicaciones Más Mencionadas ---")
    for k, v in ubicaciones.most_common(5):
        print(f"  • {k}: {v}")
    print("="*45 + "\n")

    # Guardar en JSON
    with open("reporte_metrica.json", "w", encoding="utf-8") as f:
        json.dump(reporte_dict, f, ensure_ascii=False, indent=4)
    
    print("Reporte exportado en 'reporte_metrica.json'.")

if __name__ == "__main__":
    generar_reporte()