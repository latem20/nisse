import sys
import os
import subprocess

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
from app.config import DB_PATH

st.set_page_config(page_title="Dashboard Político Riobamba", page_icon="📊", layout="wide")

# --- SIDEBAR: BOTONES DE ACCIÓN Y FILTROS ---
st.sidebar.title("⚡ Panel de Control")
st.sidebar.subheader("Acciones de Automatización")

# Botón 1: Instagram
if st.sidebar.button("📸 1a. Extraer Instagram"):
    with st.spinner("Ejecutando Scraper Instagram..."):
        res = subprocess.run([sys.executable, "-m", "app.scraper"], capture_output=True, text=True)
        st.sidebar.success("Extracción IG completada.")
        st.sidebar.text_area("Log Instagram", res.stdout, height=80)

# Botón 1b: Buscar Posts FB (Optimización de consumo)
if st.sidebar.button("🔍 1b. Buscar Posts FB"):
    with st.spinner("Buscando publicaciones recientes con comentarios..."):
        res = subprocess.run([sys.executable, "-m", "app.get_fb_posts"], capture_output=True, text=True)
        st.sidebar.success("Posts encontrados.")
        st.sidebar.text_area("Log Posts FB", res.stdout, height=80)

# Botón 1c: Extraer Comentarios FB
if st.sidebar.button("📘 1c. Extraer Facebook"):
    with st.spinner("Ejecutando Scraper Facebook..."):
        res = subprocess.run([sys.executable, "-m", "app.scraper_fb"], capture_output=True, text=True)
        st.sidebar.success("Extracción FB completada.")
        st.sidebar.text_area("Log Facebook", res.stdout, height=80)

st.sidebar.divider()

# Botón 2: Analyzer
if st.sidebar.button("🧠 2. Analizar con Ollama"):
    with st.spinner("Analizando comentarios con modelo local..."):
        res = subprocess.run([sys.executable, "-m", "app.analyzer"], capture_output=True, text=True)
        st.sidebar.success("Análisis completado.")
        st.sidebar.text_area("Log Analyzer", res.stdout, height=80)

# Botón 3: Metrics
if st.sidebar.button("📊 3. Generar Métricas"):
    with st.spinner("Actualizando métricas..."):
        res = subprocess.run([sys.executable, "-m", "app.metrics"], capture_output=True, text=True)
        st.sidebar.success("Métricas actualizadas.")
        st.sidebar.text_area("Log Metrics", res.stdout, height=80)

st.sidebar.divider()

# Cargar datos
@st.cache_data(ttl=5)
def load_data():
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("SELECT * FROM raw_comments WHERE processed = 1", conn)
    except Exception:
        df = pd.DataFrame()
    finally:
        conn.close()
    return df

df_raw = load_data()

# Filtro por Red Social
st.sidebar.subheader("🎯 Filtro de Fuente")
plataformas = ["Todas"]
if not df_raw.empty and 'platform' in df_raw.columns:
    plataformas += list(df_raw['platform'].dropna().unique())

plataforma_sel = st.sidebar.selectbox("Plataforma", plataformas)

if not df_raw.empty and 'platform' in df_raw.columns and plataforma_sel != "Todas":
    df = df_raw[df_raw['platform'] == plataforma_sel]
else:
    df = df_raw.copy()

# --- VISTA PRINCIPAL ---
st.title("📊 Monitor de Sentimiento - PDOT Riobamba")
st.markdown("Visualización territorial y análisis de percepción ciudadana para estrategia digital.")

if df.empty:
    st.info("Esperando datos... Usa la barra lateral para ejecutar la extracción y el análisis.")
else:
    st.markdown("### 📈 Resumen General")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Comentarios", len(df))
    
    top_emotion = df['emotion'].mode()[0] if not df['emotion'].empty else "N/A"
    col2.metric("Emoción Predominante", top_emotion)
    
    top_pdot = df['pdot_category'].mode()[0] if not df['pdot_category'].empty else "N/A"
    col3.metric("Categoría PDOT Crítica", top_pdot)

    top_sector = df['ubicacion'].mode()[0] if ('ubicacion' in df.columns and not df['ubicacion'].empty) else "General"
    col4.metric("Sector con Más Menciones", top_sector)

    st.divider()

    row1_col1, row1_col2 = st.columns(2)
    
    with row1_col1:
        st.subheader("Sentimiento General")
        fig_sent = px.pie(
            df, 
            names='sentiment', 
            hole=0.4, 
            color='sentiment',
            color_discrete_map={'Positivo': '#2ecc71', 'Negativo': '#e74c3c', 'Neutral': '#95a5a6', 'REQUIERE_TRADUCCION': '#f39c12'}
        )
        st.plotly_chart(fig_sent, use_container_width=True)

    with row1_col2:
        st.subheader("Menciones por Categoría PDOT")
        pdot_counts = df['pdot_category'].value_counts().reset_index()
        pdot_counts.columns = ['Categoría', 'Cantidad']
        fig_pdot = px.bar(
            pdot_counts, 
            x='Cantidad', 
            y='Categoría', 
            orientation='h',
            color='Categoría',
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        st.plotly_chart(fig_pdot, use_container_width=True)

    st.divider()

    # Estrategia de Dark Posts
    st.subheader("🎯 Orientación para Segmentación Macro (Dark Posts)")
    
    col_dp1, col_dp2 = st.columns(2)
    
    with col_dp1:
        st.markdown("**Estrategia Recomendada por Sector Amplio:**")
        st.info(
            "Dado que la geolocalización directa en comentarios es baja, se recomienda configurar "
            "segmentación geográfica amplia en Meta Ads (p. ej. Radio 5km Riobamba Urbana vs. Parroquias Rurales)."
        )
        
        top_topics = df['specific_topic'].value_counts().head(3).index.tolist() if 'specific_topic' in df.columns else []
        st.markdown(f"**Temas Clave a Enfocar en Anuncios:** {', '.join(top_topics)}")

    with col_dp2:
        st.markdown("**Matriz Rápida de Pauta:**")
        matriz_data = {
            "Zona Target Meta Ads": ["Urbano Centro/Norte", "Urbano Sur", "Parroquias Rurales"],
            "Eje Temático PDOT": ["Político / Institucional", "Económico / Movilidad", "Alineación / Necesidades Locales"],
            "Ánimo Predominante": [top_emotion, "Neutral", "Reivindicativo"]
        }
        st.table(pd.DataFrame(matriz_data))

    st.divider()

    # Registros
    st.subheader("Registros Detallados")
    cols_to_show = ['timestamp', 'sentiment', 'emotion', 'pdot_category', 'specific_topic', 'ubicacion', 'text']
    cols_existentes = [c for c in cols_to_show if c in df.columns]
    
    st.dataframe(
        df[cols_existentes].sort_values(by='timestamp', ascending=False),
        use_container_width=True,
        hide_index=True
    )