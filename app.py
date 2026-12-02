from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from engine.telemetry import load_telemetry, validate_telemetry
from engine.diagnostics import detect_events, summarize_event
from engine.reliability import assess_reliability
from engine.benchmark import run_benchmark

st.set_page_config(
    page_title="PipeGuard | Telemetry Research",
    page_icon="PG",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------
# Visual system: restrained scientific / research-instrument aesthetic
# ---------------------------------------------------------------------
NAVY = "#233C57"
BLUE = "#4C8199"
PALE_BLUE = "#EAF1F5"
INK = "#263746"
MUTED = "#71808D"
LINE = "#DCE3E8"
PAPER = "#F7F8F6"
AMBER = "#B77B32"
RED = "#A64D4D"
GREEN = "#4E7866"

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
      :root { --pg-navy:#233C57; --pg-blue:#4C8199; --pg-ink:#263746; --pg-muted:#71808D; --pg-line:#DCE3E8; }
      html, body, [class*="css"] { font-family:'DM Sans',sans-serif; color:var(--pg-ink); }
      .stApp { background:#F7F8F6; }
      [data-testid="stHeader"] { background:rgba(247,248,246,.92); }
      [data-testid="stSidebar"] { background:#F0F3F4; border-right:1px solid #DCE3E8; }
      [data-testid="stSidebar"] > div { padding-top:1.5rem; }
      .block-container { max-width:1600px; padding-top:2rem; padding-bottom:3rem; }
      h1,h2,h3 { color:#233C57 !important; letter-spacing:-.035em; }
      h1 { font-weight:600 !important; }
      h2 { font-weight:600 !important; }
      h3 { font-weight:600 !important; }
      p, li { line-height:1.65; }
      .pg-kicker { color:#71808D; font-family:'IBM Plex Mono',monospace; font-size:.68rem; letter-spacing:.11em; text-transform:uppercase; }
      .pg-brand { color:#233C57; font-size:1.12rem; font-weight:700; letter-spacing:.12em; }
      .pg-subbrand { color:#71808D; font-family:'IBM Plex Mono',monospace; font-size:.62rem; letter-spacing:.07em; margin-top:.2rem; }
      .pg-rule { border:0; border-top:1px solid #DCE3E8; margin:1.15rem 0 1.35rem 0; }
      .pg-panel { background:#FFFFFF; border:1px solid #DCE3E8; border-radius:8px; padding:1rem 1.1rem; }
      .pg-panel-label { color:#71808D; font-family:'IBM Plex Mono',monospace; font-size:.66rem; letter-spacing:.09em; text-transform:uppercase; }
      .pg-panel-value { color:#233C57; font-size:1.65rem; font-weight:600; letter-spacing:-.04em; margin-top:.35rem; }
      .pg-panel-note { color:#71808D; font-size:.76rem; margin-top:.2rem; }
      .pg-status { display:inline-block; border:1px solid #D9C69E; color:#8B642B; background:#FBF6EA; border-radius:3px; padding:4px 8px; font-family:'IBM Plex Mono',monospace; font-size:.64rem; letter-spacing:.06em; }
      .pg-section { color:#233C57; font-size:1.08rem; font-weight:600; margin-bottom:.15rem; }
      .pg-small { color:#71808D; font-size:.82rem; }
      .pg-mono { font-family:'IBM Plex Mono',monospace; }
      div[data-testid="stMetric"] { background:#FFFFFF; border:1px solid #DCE3E8; padding:14px 16px; border-radius:8px; }
      div[data-testid="stMetricLabel"] { color:#71808D; font-size:.72rem; }
      div[data-testid="stMetricValue"] { color:#233C57; font-weight:600; }
      .stTabs [data-baseweb="tab-list"] { gap:1.2rem; border-bottom:1px solid #DCE3E8; }
      .stTabs [data-baseweb="tab"] { color:#71808D; font-size:.86rem; padding:0 0 12px 0; }
      .stTabs [aria-selected="true"] { color:#233C57 !important; border-bottom-color:#4C8199 !important; }
      .stButton button, .stDownloadButton button { border-radius:5px; border:1px solid #C9D4DB; color:#233C57; background:white; }
      .stButton button:hover, .stDownloadButton button:hover { border-color:#4C8199; color:#233C57; }
      [data-testid="stDataFrame"] { border:1px solid #DCE3E8; border-radius:6px; }
      footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


def section(kicker: str, title: str, note: str = "") -> None:
    st.markdown(f'<div class="pg-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="pg-section">{title}</div>', unsafe_allow_html=True)
    if note:
        st.markdown(f'<div class="pg-small">{note}</div>', unsafe_allow_html=True)


def metric_panel(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f'<div class="pg-panel"><div class="pg-panel-label">{label}</div>'
        f'<div class="pg-panel-value">{value}</div><div class="pg-panel-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def style_figure(fig: go.Figure, height: int = 430) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="DM Sans, sans-serif", color=INK, size=12),
        margin=dict(l=12, r=18, t=42, b=12),
        title=dict(font=dict(size=14, color=NAVY), x=0.02, xanchor="left"),
        legend=dict(orientation="h", y=1.12, x=0, font=dict(size=10)),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=LINE, font=dict(color=INK)),
    )
    fig.update_xaxes(showgrid=False, linecolor=LINE, tickfont=dict(color=MUTED, size=10))
    fig.update_yaxes(showgrid=True, gridcolor="#EDF1F3", zeroline=False, tickfont=dict(color=MUTED, size=10))
    return fig


def signal_chart(data: pd.DataFrame, column: str, label: str, unit: str, color: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=data["timestamp"],
            y=data[column],
            mode="lines",
            name=label,
            line=dict(color=color, width=2),
            connectgaps=False,
            hovertemplate="%{x|%d %b %H:%M}<br>%{y:.3f} " + unit + "<extra></extra>",
        )
    )
    fig.update_layout(title=label, yaxis_title=unit, xaxis_title=None)
    return style_figure(fig, 410)


# ---------------------------------------------------------------------
# Sidebar: source and navigation
# ---------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="pg-brand">PIPEGUARD</div>', unsafe_allow_html=True)
    st.markdown('<div class="pg-subbrand">INFRASTRUCTURE TELEMETRY RESEARCH</div>', unsafe_allow_html=True)
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    st.markdown('<div class="pg-kicker">Workspace</div>', unsafe_allow_html=True)
    page = st.radio(
        "Workspace navigation",
        ["Data Lab", "System overview", "Telemetry monitor", "Incident investigation", "Telemetry reliability", "Sensor integrity", "Methodology"],
        index=0,
        label_visibility="collapsed",
    )
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    st.markdown('<div class="pg-kicker">Data source</div>', unsafe_allow_html=True)
    sample_path = Path(__file__).parent / "data" / "sample_telemetry.csv"
    uploaded = st.file_uploader("Import telemetry CSV", type=["csv"])
    if uploaded is not None:
        try:
            raw = pd.read_csv(uploaded)
        except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError) as exc:
            st.error(f"Could not read this CSV file: {exc}")
            st.stop()
        source_label = uploaded.name
        demo_mode = False
    else:
        raw = pd.read_csv(sample_path)
        source_label = "Built-in synthetic demonstration"
        demo_mode = True
    st.caption(f"Active source: {source_label}")
    st.markdown("**Required CSV fields**")
    st.code("""timestamp
ambient_temp
water_temp
flow_rate
valve_state""", language="text")
    st.download_button(
        "Download CSV template",
        "timestamp,ambient_temp,water_temp,flow_rate,valve_state\n".encode("utf-8"),
        file_name="pipeguard_csv_template.csv",
        mime="text/csv",
        width="stretch",
    )
    st.download_button(
        "Download synthetic example",
        sample_path.read_bytes(),
        file_name="pipeguard_synthetic_example.csv",
        mime="text/csv",
        width="stretch",
    )
    st.caption("Use the template for your own export. The example contains synthetic demonstration records only.")
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    st.caption("Independent research prototype · Not an operational control system")


# ---------------------------------------------------------------------
# Data preparation
# ---------------------------------------------------------------------
try:
    df = load_telemetry(raw)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

if df.empty:
    st.error("The uploaded file contains no telemetry records.")
    st.stop()

quality = validate_telemetry(df)
events = detect_events(df)
valid_time = df["timestamp"].dropna()
duration_hours = (
    (valid_time.max() - valid_time.min()).total_seconds() / 3600
    if len(valid_time) > 1
    else 0.0
)
source_badge = "SELECT DATA IN DATA LAB BELOW" if page == "Data Lab" else ("SYNTHETIC DEMONSTRATION DATA" if demo_mode else "USER-UPLOADED TELEMETRY")

# Header is intentionally restrained: this is a research instrument, not a marketing page.
left, right = st.columns([4, 1])
with left:
    st.markdown('<div class="pg-kicker">ICE STUPA SYSTEMS / TELEMETRY REVIEW</div>', unsafe_allow_html=True)
    st.title("PipeGuard")
    st.markdown(
        '<div class="pg-small">Telemetry integrity assessment and evidence-based operational event reconstruction.</div>',
        unsafe_allow_html=True,
    )
with right:
    st.markdown(f'<div style="text-align:right;padding-top:1.1rem"><span class="pg-status">{source_badge}</span></div>', unsafe_allow_html=True)
st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)

if page != "Data Lab":
    st.markdown("**What you are looking at**")
    if demo_mode:
        st.info(
            "This workspace is preloaded with a synthetic Ice Stupa-style telemetry scenario so you can explore it immediately. "
            "The flagged intervals are rule-based patterns that merit review, not confirmed fault diagnoses. "
            "All thresholds are illustrative and have not been calibrated against a real installation."
        )
    else:
        st.info(
            "The uploaded file is being screened for data-quality issues and selected flow/valve/temperature patterns. "
            "Flags are indicators for operator review, not confirmed fault diagnoses; prototype thresholds are illustrative."
        )

if page != "Data Lab":
    # Shared compact operational summary
    a, b, c, d = st.columns(4)
    with a:
        metric_panel("Telemetry records", f"{len(df):,}", "Rows in active dataset")
    with b:
        metric_panel("Flagged intervals", f"{len(events):02d}", "Rule-based indicators")
    with c:
        metric_panel("Quality observations", f"{len(quality):02d}", "Validation flags")
    with d:
        metric_panel("Observation window", f"{duration_hours:.1f} h", "From first to last timestamp")
    st.write("")

# ---------------------------------------------------------------------
# System overview
# ---------------------------------------------------------------------
if page == "System overview":
    section("01 / SYSTEM OVERVIEW", "Operational data summary", "A concise view of the current telemetry record and the checks applied to it.")
    section("SIGNAL PROFILE", "Flow-rate history", "Full-width time series across the observation window. Hover over points to inspect exact timestamps and values.")
    st.plotly_chart(
        signal_chart(df, "flow_rate", "Flow rate", "dataset units", BLUE),
        width="stretch",
        config={"responsive": True, "displaylogo": False},
    )
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    section("EVENT REGISTER", "Flagged intervals", "Patterns requiring operator review; not confirmed fault diagnoses.")
    if events:
        event_table = pd.DataFrame(
            [
                {
                    "ID": e["event_id"],
                    "Pattern": e["title"],
                    "Severity": e["severity"].upper(),
                    "Start": e["start"].strftime("%d %b %H:%M") if pd.notna(e["start"]) else "—",
                    "Observed span": f'{e["duration_minutes"]:.1f} min',
                }
                for e in events
            ]
        )
        st.dataframe(event_table, width="stretch", hide_index=True)
    else:
        st.success("No intervals were flagged by the current prototype rules.")
    if quality:
        st.caption(f"{len(quality)} data-quality observation(s) require review.")
    else:
        st.caption("No issues detected by the current data-quality checks.")
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    section("PROCESS", "Analysis sequence", "Each stage is explicit and independently inspectable.")
    steps = st.columns(4)
    for box, number, title, desc in zip(
        steps,
        ["01", "02", "03", "04"],
        ["Ingest", "Validate", "Detect", "Reconstruct"],
        [
            "Read timestamped telemetry from a CSV export.",
            "Check schema, missingness, cadence and value ranges.",
            "Apply transparent, configurable pattern rules.",
            "Review the evidence and limitations around each event.",
        ],
    ):
        with box:
            st.markdown(
                f'<div class="pg-panel"><div class="pg-kicker">{number}</div>'
                f'<div style="font-weight:600;color:{NAVY};margin:.45rem 0">{title}</div>'
                f'<div class="pg-small">{desc}</div></div>',
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------
# Telemetry monitor
# ---------------------------------------------------------------------
elif page == "Telemetry monitor":
    section("02 / TELEMETRY MONITOR", "Sensor time series", "Inspect each signal independently so unlike physical units are never placed on a shared scale.")
    signal_options = {
        "Flow rate": ("flow_rate", "dataset units", BLUE),
        "Ambient temperature": ("ambient_temp", "°C", NAVY),
        "Water temperature": ("water_temp", "°C", GREEN),
    }
    selected = st.selectbox("Signal under inspection", list(signal_options))
    column, unit, color = signal_options[selected]
    st.plotly_chart(signal_chart(df, column, selected, unit, color), width="stretch", config={"responsive": True, "displaylogo": False})
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    section("RECORD EXPLORER", "Recent telemetry rows", "Chronological records after timestamp parsing and normalisation.")
    st.dataframe(df.tail(100), width="stretch", hide_index=True)
    st.download_button(
        "Export normalised telemetry",
        df.to_csv(index=False).encode("utf-8"),
        file_name="pipeguard_normalised_telemetry.csv",
        mime="text/csv",
    )

# ---------------------------------------------------------------------
# Incident investigation
# ---------------------------------------------------------------------
elif page == "Incident investigation":
    section("03 / INCIDENT INVESTIGATION", "Event reconstruction", "Select a flagged interval to inspect its duration, evidence and surrounding signal behaviour.")
    if not events:
        st.success("No events were flagged by the configured rules.")
    else:
        labels = {
            f'{e["event_id"]}  |  {e["title"]}  |  {e["start"].strftime("%Y-%m-%d %H:%M") if pd.notna(e["start"]) else "Unknown time"}': e
            for e in events
        }
        selected_label = st.selectbox("Incident record", list(labels))
        event = labels[selected_label]
        severity_color = AMBER if event["severity"].lower() == "high" else BLUE
        st.markdown(
            f'<div class="pg-panel"><div class="pg-kicker">{event["event_id"]} / {event["code"]}</div>'
            f'<div style="font-size:1.25rem;font-weight:600;color:{NAVY};margin:.4rem 0">{event["title"]}</div>'
            f'<span style="color:{severity_color};font-family:IBM Plex Mono,monospace;font-size:.72rem">'
            f'{event["severity"].upper()} PRIORITY · {event["confidence"].upper()} CONFIDENCE</span>'
            f'<div class="pg-small" style="margin-top:.65rem">{event["description"]}</div></div>',
            unsafe_allow_html=True,
        )
        st.write("")
        x1, x2, x3 = st.columns(3)
        with x1:
            metric_panel("Start time", event["start"].strftime("%d %b %Y · %H:%M") if pd.notna(event["start"]) else "—")
        with x2:
            metric_panel("End time", event["end"].strftime("%d %b %Y · %H:%M") if pd.notna(event["end"]) else "—")
        with x3:
            metric_panel("Observed sample span", f'{event["duration_minutes"]:.1f} min', f'{event.get("sample_count", 0)} flagged sample(s)')
        st.write("")
        before = event["start"] - pd.Timedelta("15min")
        after = event["end"] + pd.Timedelta("15min")
        window = df[(df["timestamp"] >= before) & (df["timestamp"] <= after)]
        section("EVENT CONTEXT", "Signals surrounding the flagged interval", "Separate scales preserve the physical meaning of each measurement.")
        for name, col, unit, color in [
            ("Flow rate", "flow_rate", "dataset units", BLUE),
            ("Ambient temperature", "ambient_temp", "°C", NAVY),
            ("Water temperature", "water_temp", "°C", GREEN),
        ]:
            fig = signal_chart(window, col, name, unit, color)
            fig.add_vrect(x0=event["start"], x1=event["end"], fillcolor="#E9B65D", opacity=0.16, line_width=0)
            st.plotly_chart(fig, width="stretch", config={"responsive": True, "displaylogo": False})
        e1, e2 = st.columns(2)
        with e1:
            section("OBSERVED EVIDENCE", "What the telemetry shows")
            for item in event["evidence"]:
                st.markdown(f"- {item}")
        with e2:
            section("DIAGNOSTIC LIMITS", "What this event does not establish")
            st.warning(event["limitations"])
        st.caption(event.get("boundary_note", "Event boundaries are based on flagged sample timestamps."))
        st.download_button(
            "Download incident report",
            summarize_event(event).encode("utf-8"),
            file_name=f'{event["event_id"]}_report.txt',
            mime="text/plain",
        )
        st.download_button(
            "Export all flagged intervals",
            pd.DataFrame([{k: v for k, v in e.items() if k != "evidence"} for e in events]).to_csv(index=False).encode("utf-8"),
            file_name="pipeguard_event_register.csv",
            mime="text/csv",
        )

# ---------------------------------------------------------------------
# Telemetry reliability
# ---------------------------------------------------------------------
elif page == "Telemetry reliability":
    assessment = assess_reliability(df)
    section("04 / TELEMETRY RELIABILITY", "Can this dataset be trusted?", "A transparent screening of data completeness and integrity. This is not a probability that a sensor is correct or that the physical system is healthy.")
    if assessment["score"] is None:
        st.warning("Reliability is not assessable from this dataset.")
    else:
        score_col, grade_col, records_col = st.columns([1, 1, 1])
        with score_col:
            metric_panel("Screening index", f'{assessment["score"]:.1f} / 100', "Weighted score across assessable components")
        with grade_col:
            metric_panel("Review category", assessment["grade"], "Screening category, not a certification")
        with records_col:
            metric_panel("Records assessed", f'{assessment["metrics"]["records"]:,}', "Rows in the active dataset")
        st.write("")
        section("COMPONENT BREAKDOWN", "What contributes to the score", "Completeness 40%, timestamp integrity 20%, sampling cadence 30%, value plausibility 10%. If a component cannot be assessed, remaining weights are renormalised.")
        comp = pd.DataFrame(assessment["components"])
        display_comp = comp.copy()
        display_comp["score"] = display_comp["score"].map(lambda x: f"{x:.1f} / 100" if pd.notna(x) else "Not assessable")
        display_comp["weight"] = display_comp["weight"].map(lambda x: f"{x:.0%}")
        st.dataframe(display_comp[["component", "score", "weight", "detail"]], width="stretch", hide_index=True)
        chart_data = [x for x in assessment["components"] if x["score"] is not None]
        if chart_data:
            fig = go.Figure(go.Bar(
                x=[x["score"] for x in chart_data],
                y=[x["component"] for x in chart_data],
                orientation="h",
                marker_color=BLUE,
                text=[f'{x["score"]:.1f}' for x in chart_data],
                textposition="outside",
                hovertemplate="%{y}: %{x:.1f}/100<extra></extra>",
            ))
            fig.update_layout(xaxis=dict(range=[0, 110], title="Component score"), yaxis_title=None, showlegend=False)
            st.plotly_chart(style_figure(fig, 260), width="stretch")
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    section("REVIEW REQUIRED", "Data-quality observations", "These observations should be checked before interpreting an operational event.")
    if assessment["issues"]:
        for issue in assessment["issues"]:
            st.markdown(f"- {issue}")
    else:
        st.success("No additional review observations were raised by these screening rules.")
    metrics = assessment["metrics"]
    m1, m2, m3 = st.columns(3)
    with m1:
        metric_panel("Missing required cells", str(metrics.get("missing_required_cells", 0)))
    with m2:
        metric_panel("Duplicate timestamp rows", str(metrics.get("duplicate_timestamp_rows", 0)))
    with m3:
        metric_panel("Sampling gaps", str(metrics.get("sampling_gaps", "Not assessable")))
    st.info("A constant sensor signal is reported for review but is not automatically penalised: a genuinely steady physical condition can produce a constant reading. Confirm expected sensor behaviour with the operator.")
    report_lines = [
        "PipeGuard telemetry reliability screening",
        f'Screening index: {assessment["score"] if assessment["score"] is not None else "Not assessable"}',
        f'Category: {assessment["grade"]}',
        f'Records: {metrics.get("records", 0)}',
        "",
        "Components:",
    ]
    report_lines += [f'- {x["component"]}: {x["score"] if x["score"] is not None else "Not assessable"} / 100; {x["detail"]}' for x in assessment["components"]]
    report_lines += ["", "Review observations:"] + [f"- {x}" for x in assessment["issues"]]
    report_lines += ["", "This screening index is not a sensor-accuracy probability or a measure of physical system health. Generic prototype bounds and cadence rules require site-specific review."]
    st.download_button("Download reliability assessment", "\n".join(report_lines).encode("utf-8"), file_name="pipeguard_reliability_assessment.txt", mime="text/plain")

# ---------------------------------------------------------------------
# Sensor integrity
# ---------------------------------------------------------------------
elif page == "Sensor integrity":
    section("04 / SENSOR INTEGRITY", "Data-quality assessment", "Telemetry reliability is assessed separately from operational anomaly detection.")
    counts = {}
    if quality:
        qdf = pd.DataFrame(quality)
        counts = qdf["check"].value_counts().to_dict()
        q1, q2 = st.columns([1, 1.4])
        with q1:
            section("VALIDATION PROFILE", "Flags by check")
            chart = go.Figure(
                go.Bar(
                    x=list(counts.values()),
                    y=list(counts.keys()),
                    orientation="h",
                    marker_color=BLUE,
                    text=list(counts.values()),
                    textposition="outside",
                )
            )
            chart.update_layout(xaxis_title="Number of observations", yaxis_title=None, showlegend=False)
            st.plotly_chart(style_figure(chart, 280), width="stretch")
        with q2:
            section("ISSUE REGISTER", "Individual observations")
            st.dataframe(qdf, width="stretch", hide_index=True)
    else:
        st.success("No data-quality issues were detected by the current validation checks.")
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    section("VALIDATION SCOPE", "Checks currently implemented")
    checks = [
        ("Missing or unparseable values", "Identifies blank fields and timestamps or measurements that could not be parsed."),
        ("Duplicate timestamps", "Flags records sharing the same timestamp."),
        ("Irregular sampling", "Identifies unusually long gaps relative to the median observed interval."),
        ("Sanity-range violations", "Flags values outside broad prototype bounds; these are not site-calibrated limits."),
        ("Constant signals", "Flags a measurement that remains unchanged across the available records."),
    ]
    for title, desc in checks:
        st.markdown(
            f'<div style="padding:.7rem 0;border-bottom:1px solid {LINE}">'
            f'<div style="font-weight:600;color:{NAVY}">{title}</div>'
            f'<div class="pg-small">{desc}</div></div>',
            unsafe_allow_html=True,
        )
    st.caption("Validation rules and prototype ranges are defined in engine/telemetry.py.")


# ---------------------------------------------------------------------
# Data Lab: upload assessment and transparent diagnostic benchmark
# ---------------------------------------------------------------------
elif page == "Data Lab":
    section("01 / START HERE", "Enter or upload your telemetry", "This is the main input workspace. Add records in the table below, upload a CSV, or switch to the built-in synthetic example.")
    st.info("To enter values directly: choose **Enter records manually**, fill in the rows, then click **Analyse entered telemetry**. To use a file, choose **Upload a CSV**.")
    input_mode = st.radio(
        "Choose how to provide telemetry",
        ["Enter records manually", "Upload a CSV", "Use current dataset"],
        index=0,
        horizontal=True,
        key="datalab_input_mode",
    )

    if input_mode == "Upload a CSV":
        st.markdown("#### Upload your telemetry file")
        datalab_upload = st.file_uploader(
            "Choose a CSV file",
            type=["csv"],
            key="datalab_csv_upload",
            help="The file must contain timestamp, ambient_temp, water_temp, flow_rate and valve_state.",
        )
        if datalab_upload is not None:
            try:
                uploaded_raw = pd.read_csv(datalab_upload)
                df = load_telemetry(uploaded_raw)
                source_label = datalab_upload.name
                demo_mode = False
                quality = validate_telemetry(df)
                events = detect_events(df)
                st.success(f"Loaded {len(df):,} records from {datalab_upload.name}. The results below use this upload.")
            except (pd.errors.EmptyDataError, pd.errors.ParserError, UnicodeDecodeError, ValueError) as exc:
                st.error(f"Could not use this file: {exc}")
                st.stop()
        else:
            st.info("No file selected yet. Choose a CSV above before reviewing results; switch to Current dataset to return to the preloaded demonstration.")
            st.stop()

    elif input_mode == "Enter records manually":
        st.markdown("#### Enter telemetry records")
        st.caption("Add rows with the table controls. Use ISO-style timestamps where possible, temperatures in °C, consistent flow-rate units, and valve states open/closed.")
        # Start with a small, editable synthetic example rather than an empty grid.
        # These values are illustrative only and are not HIAL field measurements.
        example_manual = pd.DataFrame([
            {"timestamp": "2026-01-14T01:05:00Z", "ambient_temp": -4.0, "water_temp": 2.0, "flow_rate": 2.35, "valve_state": "open"},
            {"timestamp": "2026-01-14T01:10:00Z", "ambient_temp": -6.0, "water_temp": 1.5, "flow_rate": 2.20, "valve_state": "open"},
            {"timestamp": "2026-01-14T01:15:00Z", "ambient_temp": -7.0, "water_temp": 0.8, "flow_rate": 0.02, "valve_state": "open"},
            {"timestamp": "2026-01-14T01:20:00Z", "ambient_temp": -8.0, "water_temp": 0.4, "flow_rate": 0.00, "valve_state": "open"},
            {"timestamp": "2026-01-14T01:25:00Z", "ambient_temp": -9.0, "water_temp": 0.2, "flow_rate": 0.00, "valve_state": "open"},
        ])
        initial_manual = st.session_state.get("pipeguard_manual_rows", example_manual)
        st.info("Example values are pre-filled so you can explore the workflow immediately. They are synthetic, illustrative readings—not real HIAL data. Click any cell to edit, add rows, or replace the table with your own telemetry.")
        with st.form("pipeguard_manual_input_form"):
            edited_manual = st.data_editor(
                initial_manual,
                num_rows="dynamic",
                width="stretch",
                hide_index=True,
                key="pipeguard_manual_editor",
                column_config={
                    "timestamp": st.column_config.TextColumn("timestamp", help="Example: 2026-01-14 01:00:00"),
                    "ambient_temp": st.column_config.NumberColumn("ambient_temp (°C)", format="%.2f"),
                    "water_temp": st.column_config.NumberColumn("water_temp (°C)", format="%.2f"),
                    "flow_rate": st.column_config.NumberColumn("flow_rate", format="%.3f"),
                    "valve_state": st.column_config.SelectboxColumn("valve_state", options=["open", "closed"]),
                },
            )
            apply_manual = st.form_submit_button("Analyse entered telemetry", type="primary", width="stretch")
        if apply_manual:
            cleaned_manual = edited_manual.dropna(how="all")
            if cleaned_manual.empty:
                st.error("Add at least one telemetry row before running the analysis.")
            else:
                st.session_state["pipeguard_manual_rows"] = cleaned_manual
                try:
                    df = load_telemetry(cleaned_manual)
                    source_label = "Manually entered telemetry"
                    demo_mode = False
                    quality = validate_telemetry(df)
                    events = detect_events(df)
                    st.success(f"Applied {len(df):,} manually entered record(s). The results below use this data.")
                except (TypeError, ValueError) as exc:
                    st.error(f"Could not analyse these rows: {exc}")
                    st.stop()
        elif "pipeguard_manual_rows" in st.session_state:
            try:
                df = load_telemetry(st.session_state["pipeguard_manual_rows"])
                source_label = "Manually entered telemetry"
                demo_mode = False
                quality = validate_telemetry(df)
                events = detect_events(df)
                st.caption("Showing the last manually applied dataset.")
            except (TypeError, ValueError) as exc:
                st.error(f"Saved manual rows could not be loaded: {exc}")
                st.stop()
        else:
            # Analyse the pre-filled example immediately so the page demonstrates
            # the complete workflow before the user edits or submits anything.
            try:
                df = load_telemetry(initial_manual)
                source_label = "Editable synthetic example"
                demo_mode = True
                quality = validate_telemetry(df)
                events = detect_events(df)
                st.caption("Showing the live analysis of the pre-filled example. Edit the table and press Analyse to refresh these results.")
            except (TypeError, ValueError) as exc:
                st.error(f"Could not load the example records: {exc}")
                st.stop()

    else:
        st.markdown("#### Current dataset")
        st.write(f"**Active file:** {source_label}")
        if demo_mode:
            st.info("The built-in synthetic demonstration is active. It is ready to explore; it is not real HIAL telemetry.")
        else:
            st.success("The current sidebar upload is active.")

    st.markdown("**Required columns**")
    st.code("timestamp, ambient_temp, water_temp, flow_rate, valve_state", language="text")
    st.caption("Timestamps should be parseable date/time values; temperatures are in °C; flow-rate units must be consistent within the file; valve_state should identify open/closed.")
    st.markdown("### 2. Dataset screening")
    assessment = assess_reliability(df)
    s1, s2, s3, s4 = st.columns(4)
    with s1:
        metric_panel("Screening index", f'{assessment["score"]:.1f}/100' if assessment["score"] is not None else "N/A", "Data-quality heuristic only")
    with s2:
        metric_panel("Records", f'{len(df):,}', "Rows imported")
    with s3:
        metric_panel("Rule flags", str(len(events)), "Event episodes")
    with s4:
        metric_panel("Quality observations", str(len(quality)), "Issues for review")
    if assessment["score"] is not None:
        comp = pd.DataFrame(assessment["components"])
        display_comp = comp.copy()
        display_comp["score"] = display_comp["score"].map(lambda x: f"{x:.1f}/100" if pd.notna(x) else "Not assessable")
        display_comp["weight"] = display_comp["weight"].map(lambda x: f"{x:.0%}")
        st.dataframe(display_comp[["component", "score", "weight", "detail"]], width="stretch", hide_index=True)
    if quality:
        st.warning("Review these data-quality observations before interpreting the event flags.")
        st.dataframe(pd.DataFrame(quality), width="stretch", hide_index=True)
    else:
        st.success("No issues were detected by the current data-quality checks. This does not certify sensor accuracy.")
    st.markdown("### 3. What PipeGuard found")
    if events:
        st.warning(f"PipeGuard flagged {len(events)} event episode(s) for review. These are patterns in the supplied readings, not confirmed physical faults.")
        for event in events:
            st.markdown(f"**{event['title']}** · {event['severity'].upper()} priority")
            st.write(event["description"])
            st.caption("Evidence: " + " · ".join(event["evidence"]))
            st.caption("Limit: " + event["limitations"])
    else:
        st.success("No event patterns were flagged by the current rules. This means only that these specific rules did not trigger—not that the system is guaranteed healthy.")

    st.markdown("### 4. Telemetry charts")
    st.caption("Inspect the signals over time. Each measurement has its own scale and units.")
    chart_cols = st.columns(2)
    with chart_cols[0]:
        st.plotly_chart(signal_chart(df, "flow_rate", "Flow rate", "dataset units", BLUE), width="stretch", config={"responsive": True, "displaylogo": False})
    with chart_cols[1]:
        st.plotly_chart(signal_chart(df, "ambient_temp", "Ambient temperature", "°C", NAVY), width="stretch", config={"responsive": True, "displaylogo": False})
    st.plotly_chart(signal_chart(df, "water_temp", "Water temperature", "°C", GREEN), width="stretch", config={"responsive": True, "displaylogo": False})

    st.markdown("### 5. Rule-based event register")
    if events:
        event_rows = [{
            "Event": e["event_id"], "Pattern": e["title"], "First flagged sample": e["start"],
            "Last flagged sample": e["end"], "Samples": e["sample_count"],
            "Priority": e["severity"], "Interpretation": "Review required; not a root-cause diagnosis"
        } for e in events]
        st.dataframe(pd.DataFrame(event_rows), width="stretch", hide_index=True)
    else:
        st.info("No event patterns were flagged by the current rules.")
    st.download_button("Download this dataset's screening report",
        ("PipeGuard dataset screening\n"
         f"Source: {source_label}\nRecords: {len(df)}\n"
         f"Screening index: {assessment['score']}\n"
         f"Rule event episodes: {len(events)}\n"
         f"Quality observations: {len(quality)}\n\n"
         "This score is not diagnostic accuracy, sensor accuracy, or a measure of physical system health.\n"
         + "\n".join(f"- {issue}" for issue in assessment["issues"])
        ).encode("utf-8"),
        file_name="pipeguard_dataset_screening.txt", mime="text/plain")
    st.markdown("---")
    st.markdown("### 6. Diagnostic rule benchmark")
    benchmark = run_benchmark()
    b1, b2, b3, b4 = st.columns(4)
    with b1:
        metric_panel("Precision", f'{benchmark["precision"]:.1f}%', "Synthetic labelled cases")
    with b2:
        metric_panel("Recall", f'{benchmark["recall"]:.1f}%', "Synthetic labelled cases")
    with b3:
        metric_panel("F1 score", f'{benchmark["f1"]:.1f}%', "Synthetic labelled cases")
    with b4:
        metric_panel("Exact case match", f'{benchmark["exact_match_rate"]:.1f}%', f'{benchmark["passed_cases"]}/{benchmark["case_count"]} cases')
    st.dataframe(benchmark["cases"], width="stretch", hide_index=True)
    st.caption("These figures measure agreement with six hand-authored test scenarios built around the current rules. They are software regression checks, not independent model accuracy or evidence of performance on real Ice Stupa telemetry.")
    st.download_button("Download benchmark results",
        benchmark["cases"].to_csv(index=False).encode("utf-8"),
        file_name="pipeguard_synthetic_benchmark.csv", mime="text/csv")
    st.warning("A reliable real-world accuracy estimate requires operator-labelled historical events and normal-operation records. PipeGuard cannot uniquely identify freezing, blockage, supply loss, valve faults or sensor faults from these five fields alone.")

# ---------------------------------------------------------------------
# Methodology and limitations
# ---------------------------------------------------------------------
elif page == "Methodology":
    section("05 / METHODOLOGY", "Transparent rules. Qualified conclusions.", "PipeGuard is a research prototype for post-event telemetry review.")
    st.markdown(
        """
        **Processing pipeline**

        1. **Ingest** — read a CSV export containing timestamp, ambient temperature,
           water temperature, flow rate and commanded valve state.
        2. **Validate** — parse timestamps, normalise valve states and inspect missing
           values, duplicate records, sampling gaps, broad sanity ranges and constant signals.
        3. **Detect** — apply explicit rules to identify selected flow/valve/temperature patterns.
        4. **Reconstruct** — inspect the time window around each flagged interval and export its evidence.
        5. **Qualify** — report diagnostic limitations rather than presenting a pattern as a confirmed physical cause.
        """
    )
    st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
    section("RULE SET", "Operational patterns")
    rule_rows = [
        ("Cold-context flow interruption", "Low flow + valve reported open + at least one temperature at/below the configured cold threshold."),
        ("Valve/flow state mismatch", "Low flow + valve reported open, without the configured cold-context trigger."),
        ("Flow reported while closed", "Non-trivial flow while the valve is reported closed."),
    ]
    for title, desc in rule_rows:
        st.markdown(
            f'<div style="padding:.75rem 0;border-bottom:1px solid {LINE}">'
            f'<div style="font-weight:600;color:{NAVY}">{title}</div><div class="pg-small">{desc}</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")
    st.warning(
        "A low-flow event cannot be reliably classified as a frozen pipe, blockage, burst, "
        "upstream supply interruption, valve fault or sensor fault using these five fields alone. "
        "Pressure, actual valve-position feedback, sensor placement, system topology and field inspection "
        "would improve diagnosis."
    )
    st.markdown("**Prototype thresholds**")
    st.code("Ambient cold threshold: -5.0 °C\nWater cold threshold: 1.0 °C\nLow-flow threshold: 0.05 (dataset units)", language="text")
    st.caption("Thresholds are illustrative and uncalibrated. They must be reviewed with operators before use on real telemetry.")

# Persistent footer note
st.markdown('<hr class="pg-rule">', unsafe_allow_html=True)
st.markdown(
    '<div class="pg-kicker">PIPEGUARD · INDEPENDENT STUDENT RESEARCH PROTOTYPE · NOT AFFILIATED WITH OR ENDORSED BY HIAL</div>',
    unsafe_allow_html=True,
)
