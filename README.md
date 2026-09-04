# 📊 Nisse - Monitor de Sentimiento

Sistema local y enfocado en la privacidad para el monitoreo de conversación pública en redes sociales (Instagram y Facebook), los perfiles se procesan como hashes y son de anonimización -SHA-256- para username y la base de datos -social_listening.db- es SQLite nativa en texto plano. 

La privacidad se maneja mediante anonimización de identidades y procesamiento 100% local.

El pipeline realiza scraping de comentarios, procesa los textos mediante un modelo **Llama 3.1** local vía **Ollama** para categorizar sentimientos, emociones y ejes temáticos del PDOT, y despliega los resultados en un dashboard interactivo en **Streamlit** enfocado en segmentación macro para pauta (*Dark Posts*).

---

## 🛠️ Requisitos Previos

* **Python 3.10+**
* **Ollama** instalado localmente con el modelo Llama 3.1 cargado (`ollama run llama3.1`).
* Cuenta y API Token en **Apify**.

---

## ⚙️ Archivos de Configuración Local

Por razones de seguridad y privacidad, las bases de datos, credenciales y archivos de fuentes de extracción **no están incluidos en este repositorio** y deben crearse manualmente en la raíz del proyecto antes de ejecutar las automatizaciones. Los datos sensibles (credenciales y bases de datos locales) se almacenan **cifrados**.

### 1. Variables de Entorno (`.env`)

Crea un archivo llamado `.env` en la raíz del proyecto con la siguiente estructura:

```env
APIFY_TOKEN=tu_apify_token_aqui
```

### 2. Archivos de Fuentes (`.txt`)

Crea los siguientes archivos de texto en la raíz del proyecto para definir qué páginas y publicaciones monitorear:

#### `fuentes_ig.txt`
Contiene las URLs directas de las publicaciones de Instagram de las cuales se extraerán comentarios.

Ejemplo de contenido:
```
https://www.instagram.com/p/C_EXAMPLE1/
https://www.instagram.com/p/C_EXAMPLE2/
```

#### `fuentes_fb_perfiles.txt`
Contiene las URLs de las páginas o perfiles principales de Facebook que se explorarán para detectar publicaciones recientes con interacción.

Ejemplo de contenido:
```
https://www.facebook.com/LaPrensaEc
```

#### `fuentes_fb.txt`
Contiene las URLs de las publicaciones específicas de Facebook a extraer. Este archivo se puede llenar manualmente o se genera/actualiza automáticamente al ejecutar la búsqueda de publicaciones desde el sistema.

Ejemplo de contenido:
```
https://www.facebook.com/LaPrensaEc/posts/pfbid02...
```

---

## 🚀 Flujo de Ejecución

### Iniciar el Dashboard

```powershell
streamlit run app/dashboard.py
```

### Flujo de Trabajo desde el Dashboard

1. **Extracción de datos**
   - **1a. Extraer Instagram:** Lee `fuentes_ig.txt` e inyecta comentarios en la base de datos con etiqueta `IG`.
   - **1b. Buscar Posts FB:** Revisa `fuentes_fb_perfiles.txt`, detecta publicaciones con comentarios y guarda las URLs en `fuentes_fb.txt`.
   - **1c. Extraer Facebook:** Lee `fuentes_fb.txt` e inyecta comentarios en la base de datos con etiqueta `FB`.
2. **Analizar con Ollama:** Ejecuta la clasificación de sentimiento y PDOT usando el LLM local.
3. **Generar Métricas:** Actualiza la matriz y las métricas para la toma de decisiones en el panel.



