import json
from pathlib import Path
import streamlit as st
import pandas as pd

st.set_page_config(page_title="VoiceGuard Audit Console", layout="wide")
st.title("Yubi VoiceGuard — Audit Console")
st.caption("Local demonstration dashboard · Synthetic/sample audit data unless connected to a real ingestion system")

report_path = Path("output/audit_report.json")
if not report_path.exists():
    st.warning("No batch report found. Run `make run` or upload an audit_report.json below.")
    uploaded = st.file_uploader("Upload audit_report.json", type=["json"])
    if uploaded is None:
        st.stop()
    records = json.load(uploaded)
else:
    records = json.loads(report_path.read_text(encoding="utf-8"))

df = pd.DataFrame([{
    "call_id": r["call_id"], "risk_score": r["risk_score"],
    "status": r["status"], "finding_count": len(r["findings"])
} for r in records])

c1, c2, c3 = st.columns(3)
c1.metric("Calls audited", len(df))
c2.metric("Flagged calls", int((df.finding_count > 0).sum()))
c3.metric("Total findings", int(df.finding_count.sum()) if len(df) else 0)

st.subheader("Risk distribution")
if len(df):
    st.bar_chart(df["status"].value_counts())
    st.subheader("Call-level audit results")
    st.dataframe(df.sort_values("risk_score", ascending=False), use_container_width=True)
    selected = st.selectbox("Inspect call", df.call_id.tolist())
    record = next(r for r in records if r["call_id"] == selected)
    st.json(record)
else:
    st.info("The report contains no calls.")
