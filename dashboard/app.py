from pathlib import Path

import plotly.express as px
import streamlit as st

from cfgi.detection import detect_signals
from cfgi.ingestion import ingest_csv

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic" / "cfgi_events.csv"

st.set_page_config(page_title="CFGI — Fraud Analytics", layout="wide")
st.title("CFGI — Fraud Analytics")
st.caption("Datos sintéticos SIMULATED. Las señales requieren revisión humana.")

if not DATA.exists():
    st.error("Dataset no encontrado. Ejecuta: python scripts/run_demo.py")
    st.stop()

frame, validation = ingest_csv(DATA)
result = detect_signals(frame)

st.metric("Eventos procesados", len(result))
st.metric("Registros rechazados", validation.rejected_rows)
st.metric("Señales generadas", int((result.signal_count > 0).sum()))

col1, col2 = st.columns(2)
with col1:
    st.subheader("Distribución de riesgo")
    st.plotly_chart(px.histogram(result, x="risk_band", color="risk_band"), use_container_width=True)
with col2:
    st.subheader("Transacciones por día")
    daily = result.assign(day=result.timestamp.dt.date).groupby("day", as_index=False).size()
    st.plotly_chart(px.line(daily, x="day", y="size"), use_container_width=True)

st.subheader("Filtros")
rules = sorted({rule for values in result.signal_ids for rule in values})
selected_rule = st.selectbox("Regla", ["ALL"] + rules)
selected = result if selected_rule == "ALL" else result[result.signal_ids.map(lambda values: selected_rule in values)]
st.dataframe(selected[["event_id", "timestamp", "user_id", "amount", "risk_score", "risk_band", "signal_ids", "human_review_required"]].head(500), use_container_width=True)
