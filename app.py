from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

from engine.telemetry import load_telemetry, validate_telemetry
from engine.diagnostics import detect_events, summarize_event

st.set_page_config(page_title="PipeGuard", page_icon="🧊", layout="wide")
st.title("🧊 PipeGuard")
st.caption("Explainable telemetry integrity checks and operational event replay for Ice Stupa pipeline systems")
st.info("Research prototype. Demo data is synthetic; alerts are rule-based indicators, not confirmed field diagnoses.")

with st.sidebar:
    st.header("Telemetry source")
    uploaded = st.file_uploader("Upload a CSV telemetry log", type=["csv"])
    if uploaded:
        raw = pd.read_csv(uploaded)
        source_label = uploaded.name
    else:
        sample_path = Path(__file__).parent / "data" / "sample_telemetry.csv"
        raw = pd.read_csv(sample_path)
        source_label = "Built-in synthetic demonstration"
    st.caption(f"Source: {source_label}")
    st.markdown("**Expected columns**")
    st.code("timestamp\nambient_temp\nwater_temp\nflow_rate\nvalve_state", language="text")

try:
    df = load_telemetry(raw)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

quality = validate_telemetry(df)
events = detect_events(df)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Records", f"{len(df):,}")
m2.metric("Flagged events", len(events))
m3.metric("Data-quality flags", len(quality))
m4.metric("Time span", f"{(df.timestamp.max()-df.timestamp.min()).total_seconds()/3600:.1f} h")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Event replay", "Data quality", "Methodology"])
with tab1:
    st.subheader("Telemetry overview")
    metric = st.selectbox("Signal", ["flow_rate", "ambient_temp", "water_temp"], format_func=lambda x: {"flow_rate":"Flow rate", "ambient_temp":"Ambient temperature", "water_temp":"Water temperature"}[x])
    fig = px.line(df, x="timestamp", y=metric, title=f"{metric.replace('_',' ').title()} over time")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df.tail(20), use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Detected operational events")
    if not events:
        st.success("No events were flagged by the configured rules.")
    else:
        options = {f"{e['event_id']} · {e['title']} · {e['start'].strftime('%Y-%m-%d %H:%M:%S')}": e for e in events}
        selected_label = st.selectbox("Select an event", list(options))
        event = options[selected_label]
        st.markdown(f"### {event['title']}")
        st.warning(event["severity"] + " · " + event["confidence"] + " confidence")
        st.write(event["description"])
        st.markdown("**Evidence**")
        for item in event["evidence"]:
            st.write("- " + item)
        st.markdown("**What this does not establish**")
        st.write(event["limitations"])
        window = df[(df.timestamp >= event["start"] - pd.Timedelta(minutes=15)) & (df.timestamp <= event["end"] + pd.Timedelta(minutes=15))]
        fig = px.line(window, x="timestamp", y=["flow_rate", "ambient_temp", "water_temp"], title="Event context (different units; inspect individually)")
        st.plotly_chart(fig, use_container_width=True)
        st.download_button("Download event report", summarize_event(event), file_name=f"{event['event_id']}_report.txt")
    if events:
        st.download_button("Export all event flags as CSV", pd.DataFrame([{k:v for k,v in e.items() if k not in ("evidence",)} for e in events]).to_csv(index=False), file_name="pipeguard_events.csv", mime="text/csv")

with tab3:
    st.subheader("Telemetry quality checks")
    if quality:
        st.dataframe(pd.DataFrame(quality), use_container_width=True, hide_index=True)
    else:
        st.success("No data-quality issues detected by the current checks.")
    st.caption("Checks cover missing values, duplicate timestamps, irregular sampling, invalid ranges and stale/constant signals. Thresholds are configurable in engine/telemetry.py.")

with tab4:
    st.subheader("How PipeGuard works")
    st.markdown("""
    1. **Ingest** timestamped telemetry from a CSV export.
    2. **Validate** schema, timestamp order, missingness, duplicates and basic physical ranges.
    3. **Detect** patterns such as low-temperature flow interruption and valve/flow inconsistency.
    4. **Replay** the time window around each event and present the evidence.
    5. **Qualify** conclusions: the tool flags patterns, not definitive physical root causes.

    **Important limitations:** with ambient temperature, water temperature, flow rate and commanded valve state alone, a stopped flow cannot reliably be classified as a frozen pipe, blockage, burst, supply interruption or failed valve. Pressure, actual valve-position feedback, sensor placement and site-specific operating thresholds would improve diagnosis.
    """)
