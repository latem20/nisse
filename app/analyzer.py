import sqlite3
import json
import requests
from app.config import DB_PATH

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.1" 

def setup_database(conn):
    cursor = conn.cursor()
    # Aseguramos todas las columnas necesarias, incluyendo processed
    columnas = ["processed", "sentiment", "emotion", "pdot_category", "specific_topic", "ubicacion", "raw_json"]
    for col in columnas:
        try:
            # processed inicia en 0 por defecto
            tipo = "INTEGER DEFAULT 0" if col == "processed" else "TEXT"
            cursor.execute(f"ALTER TABLE raw_comments ADD COLUMN {col} {tipo}")
        except sqlite3.OperationalError:
            pass
    conn.commit()

def analizar_con_ollama(comentario):
    prompt = f"""
    Actúa como un analista de datos sociopolíticos del cantón Riobamba, Ecuador.
    Analiza el siguiente comentario ciudadano extraído de redes sociales.

    REGLAS:
    1. Si el texto está en Kichwa o contiene léxico Kichwa no traducible, devuelve "REQUIERE_TRADUCCION" en sentimiento y emocion.
    2. Si el comentario no tiene relación con temas del cantón, usa categoria_pdot = "Ninguna".
    3. El tema_especifico debe ser un resumen de 2 a 5 palabras del problema o asunto.
    4. Para ubicacion, identifica si menciona un barrio, parroquia, calle o sector (ej. Lizarzaburu, Yaruquíes, Veloz, Cacha, Pungalá, La Estación, Maldonado, Calpi, Licán, San Juan). Si no menciona ninguno, devuelve "General".

    Devuelve ÚNICAMENTE un objeto JSON válido con estas claves exactas:
    - "sentimiento": "Positivo", "Negativo", "Neutral" o "REQUIERE_TRADUCCION"
    - "emocion": Emoción principal (Enojo, Esperanza, Miedo, Apatía, Aprobación, Frustración, Alegría, Tristeza, Indignación, Preocupación)
    - "categoria_pdot": "Biofísico", "Económico", "Social", "Asentamientos Humanos", "Político Institucional" o "Ninguna"
    - "tema_especifico": Resumen del problema (2-5 palabras)
    - "ubicacion": Sector mencionado o "General"


    Comentario: "{comentario}"
    """
    
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "format": "json" 
    }
    
    try:
        # Timeout de 60s por inferencia
        respuesta = requests.post(OLLAMA_URL, json=payload, timeout=60)
        respuesta.raise_for_status()
        return json.loads(respuesta.json()['response'])
    except Exception as e:
        print(f"Error procesando con Ollama: {e}")
        return None

def main():
    print("Iniciando Agente Minero (Llama 3.1)...")
    conn = sqlite3.connect(DB_PATH)
    setup_database(conn)
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, text FROM raw_comments WHERE processed IS NULL OR processed = 0 LIMIT 100")
    comentarios = cursor.fetchall()
    
    if not comentarios:
        print("No hay comentarios pendientes por procesar.")
        conn.close()
        return

    exitos = 0
    for row in comentarios:
        id_comentario, texto = row[0], row[1]
        print(f"Procesando ID {id_comentario}...")
        analisis = analizar_con_ollama(texto)
        if analisis:
            cursor.execute('''
                UPDATE raw_comments 
                SET processed = 1, 
                    sentiment = ?, emotion = ?, pdot_category = ?, specific_topic = ?, ubicacion = ?, raw_json = ?
                WHERE id = ?
            ''', (
                analisis.get("sentimiento", "Desconocido"),
                analisis.get("emocion", "Desconocida"),
                analisis.get("categoria_pdot", "Desconocida"),
                analisis.get("tema_especifico", "Desconocido"),
                analisis.get("ubicacion", "General"),
                json.dumps(analisis),
                id_comentario
            ))
            exitos += 1
            
    conn.commit()
    conn.close()
    print(f"\nLote procesado exitosamente: {exitos}/{len(comentarios)} comentarios actualizados.")

if __name__ == "__main__":
    main()