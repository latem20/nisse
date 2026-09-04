import sys
import os

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from apify_client import ApifyClient
from app.config import APIFY_TOKEN

def main():
    if not APIFY_TOKEN:
        print("Error: Configura APIFY_TOKEN en .env")
        return

    # Leer perfiles a monitorear
    ruta_perfiles = os.path.join(ROOT_DIR, "fuentes_fb_perfiles.txt")
    if not os.path.exists(ruta_perfiles):
        # Crear archivo con ejemplo si no existe
        with open(ruta_perfiles, "w", encoding="utf-8") as f:
            f.write("https://www.facebook.com/people/La-Prensa-Ec/100025889420299/\n")
        print(f"Se creó {ruta_perfiles}. Agrega las URLs de las páginas de FB ahí.")

    with open(ruta_perfiles, "r", encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]

    if not urls:
        print("No hay URLs en fuentes_fb_perfiles.txt")
        return

    print(f"Buscando posts recientes en {len(urls)} páginas...")
    client = ApifyClient(APIFY_TOKEN)

    run_input = {
        "startUrls": [{"url": url} for url in urls],
        "resultsLimit": 10,  # Máximo 10 posts por página para cuidar créditos
    }

    # Actor rápido de posts
    run = client.actor("apify/facebook-posts-scraper").call(
        run_input=run_input,
        memory_mbytes=256  # Mínimo consumo de RAM
    )

    dataset_id = getattr(run, "default_dataset_id", None) or run.get("defaultDatasetId")
    posts_enco client.dataset(dataset_id).iterate_items()
        # Validar si el post tiene comentarios
        comments_count = item.get("commentsCount", 0) or 0
        post_url = item.get("url") or item.get("postUrl")
        
        if post_url and comments_count > 0:
            posts_encontrados.append(post_url)

    # Guardar los links en fuentes_fb.txt para que los consuma scraper_fb.py
    ruta_fuentes_fb = os.path.join(ROOT_DIR, "fuentes_fb.txt")
    with open(ruta_fuentes_fb, "w", encoding="utf-8") as f:
        for url in posts_encontrados:
            f.write(f"{url}\n")

    print(f" Se encontraron {len(posts_encontrados)} posts con comentarios. Guardados en fuentes_fb.txt")

if __name__ == "__main__":
    main()