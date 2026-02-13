import re
import pandas as pd
import streamlit as st

st.set_page_config(page_title="PESTA Trend Scanner – Radical Customs", layout="wide")

st.title("PESTA Trend Scanner – Radical Customs (Colombia)")
st.caption("Pega datos crudos (extractos de reportes). La app sugiere 10 tendencias base y muestra trazabilidad por palabras clave. Edita y exporta a CSV.")

# --- Trend template (10) ---
TRENDS = [
    {
        "Tendencia": "La compra omnicanal (redes + WhatsApp + marketplace + tienda física) se vuelve el estándar en autopartes y accesorios",
        "PESTA": "Tecnológica",
        "Keywords": ["e-commerce", "comercio electrónico", "transacciones", "online", "marketplace", "whatsapp", "digital", "móvil", "mobile"]
    },
    {
        "Tendencia": "Redes sociales se consolidan como motor de descubrimiento de tendencias estéticas y performance (Instagram/TikTok)",
        "PESTA": "Social",
        "Keywords": ["instagram", "tiktok", "redes sociales", "social media", "reels", "viral", "contenido", "influencer", "audiencia"]
    },
    {
        "Tendencia": "Dependencia de importaciones mantiene volatilidad estructural en precios y disponibilidad de autopartes/accesorios",
        "PESTA": "Económica",
        "Keywords": ["import", "importación", "dólar", "trm", "flete", "aduana", "arancel", "logística", "costos"]
    },
    {
        "Tendencia": "Cambios arancelarios y política comercial vuelven la planeación de inventario una variable política (aranceles/contingentes)",
        "PESTA": "Política",
        "Keywords": ["arancel", "decreto", "contingente", "mincit", "dian", "política comercial", "aduanas"]
    },
    {
        "Tendencia": "Mayor presión institucional contra contrabando y comercio ilegal de autopartes",
        "PESTA": "Política",
        "Keywords": ["contrabando", "aprehensiones", "incaut", "polfa", "dian", "ilegal", "falsedad marcaria"]
    },
    {
        "Tendencia": "Customización “compliance-first”: migración a modificaciones compatibles con normas (ruido, luces, etc.)",
        "PESTA": "Política",
        "Keywords": ["ruido", "decibeles", "ley", "luces", "exploradoras", "escape", "emisiones", "norma", "sanción", "inmoviliz"]
    },
    {
        "Tendencia": "Electrificación (EV/híbridos) cambia el aftermarket y exige nuevas capacidades del taller",
        "PESTA": "Ambiental",
        "Keywords": ["eléctrico", "híbrido", "ev", "cargador", "batería", "movilidad sostenible", "matrículas", "infraestructura"]
    },
    {
        "Tendencia": "Crecimiento del parque automotor (especialmente motos) amplía el mercado potencial de accesorios y repuestos",
        "PESTA": "Económica",
        "Keywords": ["parque automotor", "runt", "motocicletas", "matrículas", "vehículos activos", "traspasos"]
    },
    {
        "Tendencia": "La información de compatibilidad (fitment) se vuelve requisito mínimo para decidir compra/instalación",
        "PESTA": "Tecnológica",
        "Keywords": ["compatibilidad", "referencia", "modelo", "ficha técnica", "fitment", "especificaciones", "SKU", "catálogo"]
    },
    {
        "Tendencia": "Velocidad y conveniencia se convierten en parte de la ‘calidad percibida’ del servicio",
        "PESTA": "Social",
        "Keywords": ["tiempo", "rápido", "entrega", "mismo día", "agenda", "respuesta", "servicio al cliente", "whatsapp"]
    },
]

def split_sentences(text: str):
    # Simple sentence split for Spanish/English
    text = re.sub(r"\s+", " ", text.strip())
    if not text:
        return []
    parts = re.split(r"(?<=[\.\!\?])\s+", text)
    return [p.strip() for p in parts if p.strip()]

def find_evidence(sentences, keywords):
    hits=[]
    kw = [k.lower() for k in keywords]
    for s in sentences:
        s_low=s.lower()
        if any(k in s_low for k in kw):
            hits.append(s)
    return hits[:4]  # keep it short

left, right = st.columns([1,1], gap="large")

with left:
    raw = st.text_area("Módulo 1 — Ingesta de datos (pega reportes crudos aquí)", height=280, placeholder="Pega aquí extractos de EMIS/Euromonitor o de fuentes abiertas (RUNT, DIAN, CCCE, etc.).")
    st.markdown("**Tip:** mientras más texto pegues, mejores fragmentos de trazabilidad podrá mostrar la app.")
    generate = st.button("Módulo 2–4 — Generar matriz base (10 tendencias)")

with right:
    st.subheader("Salida: Matriz editable")
    if "matrix" not in st.session_state:
        st.session_state.matrix = pd.DataFrame([{
            "Tendencia": t["Tendencia"],
            "PESTA": t["PESTA"],
            "Driver": "",
            "Oportunidad": "",
            "Amenaza": "",
            "Evidencia (del texto pegado)": ""
        } for t in TRENDS])

    if generate:
        sents = split_sentences(raw)
        rows=[]
        for t in TRENDS:
            evidence = find_evidence(sents, t["Keywords"])
            rows.append({
                "Tendencia": t["Tendencia"],
                "PESTA": t["PESTA"],
                "Driver": "— editar por el equipo —",
                "Oportunidad": "— editar por el equipo —",
                "Amenaza": "— editar por el equipo —",
                "Evidencia (del texto pegado)": "\n".join(evidence) if evidence else "No se encontró evidencia directa en el texto pegado (usar evidencia externa + criterio del equipo)."
            })
        st.session_state.matrix = pd.DataFrame(rows)

    edited = st.data_editor(
        st.session_state.matrix,
        use_container_width=True,
        num_rows="fixed"
    )

    st.download_button(
        "Exportar matriz a CSV",
        data=edited.to_csv(index=False).encode("utf-8"),
        file_name="matriz_tendencias_radical_customs.csv",
        mime="text/csv"
    )

st.divider()
st.subheader("Módulo 2 — Clasificación PESTA (conteo rápido)")
counts = edited["PESTA"].value_counts()
st.bar_chart(counts)

st.subheader("Módulo 3 — Drivers (factores de cambio)")
st.write("Asegúrate de que cada Driver explique **qué empuja** la tendencia (tecnología, regulación, comportamiento del consumidor, etc.).")

st.subheader("Módulo 4 — Matriz de impacto (Oportunidades / Amenazas)")
st.write("Recuerda: lo que sale aquí es un primer borrador. **El entregable exige curaduría humana**: ajustar a la realidad de Radical Customs.")
