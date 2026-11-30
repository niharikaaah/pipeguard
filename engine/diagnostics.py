import pandas as pd

# Prototype thresholds only. Replace with validated, site-specific operating limits.
AMBIENT_COLD_C = -5.0
WATER_COLD_C = 1.0
LOW_FLOW = 0.05

def detect_events(df: pd.DataFrame) -> list[dict]:
    events = []
    if df.empty:
        return events
    d = df.copy()
    d["low_flow"] = d["flow_rate"].notna() & (d["flow_rate"] <= LOW_FLOW)
    d["valve_open"] = d["valve_state"].eq("open")
    d["cold_context"] = (d["ambient_temp"] <= AMBIENT_COLD_C) | (d["water_temp"] <= WATER_COLD_C)
    masks = [
        ("cold_flow_interruption", "Cold-condition flow interruption", d["low_flow"] & d["valve_open"] & d["cold_context"], "high", "possible", "Flow is low while the valve is reported open and at least one temperature signal is near/below the configured cold threshold.", "This does not prove ice formation or locate an obstruction. Confirm with pressure, physical inspection and valve-position feedback."),
        ("valve_flow_mismatch", "Valve/flow state mismatch", d["low_flow"] & d["valve_open"] & ~d["cold_context"], "medium", "possible", "Flow is low while the valve is reported open without the configured cold-condition trigger.", "Could reflect supply interruption, obstruction, valve fault, sensor fault or an unsuitable threshold; not a root-cause diagnosis."),
        ("flow_when_closed", "Flow reported while valve closed", (~d["low_flow"]) & d["valve_state"].eq("closed") & d["flow_rate"].notna(), "medium", "possible", "Non-trivial flow is recorded while the valve state is reported closed.", "Could be leakage, delayed flow response, incorrect state logging or flowmeter error. Confirm actual valve position and sensor calibration."),
    ]
    for code, title, mask, severity, confidence, desc, limits in masks:
        active = mask.fillna(False)
        groups = (active != active.shift(fill_value=False)).cumsum()
        for _, idxs in active[active].groupby(groups[active]).groups.items():
            rows = d.loc[list(idxs)]
            start, end = rows["timestamp"].iloc[0], rows["timestamp"].iloc[-1]
            evidence = [f"{len(rows)} record(s) in the flagged interval", f"Minimum recorded flow: {rows['flow_rate'].min():.3f}"]
            if rows["ambient_temp"].notna().any(): evidence.append(f"Minimum ambient temperature: {rows['ambient_temp'].min():.1f} °C")
            if rows["water_temp"].notna().any(): evidence.append(f"Minimum water temperature: {rows['water_temp'].min():.1f} °C")
            events.append({"event_id": f"EVT-{len(events)+1:03d}", "code": code, "title": title, "severity": severity, "confidence": confidence, "start": start, "end": end, "duration_minutes": (end-start).total_seconds()/60 if pd.notna(start) and pd.notna(end) else 0, "description": desc, "evidence": evidence, "limitations": limits})
    return sorted(events, key=lambda e: e["start"])

def summarize_event(event: dict) -> str:
    lines = [f"PipeGuard event report: {event['event_id']}", f"Event: {event['title']}", f"Rule: {event['code']}", f"Start: {event['start']}", f"End: {event['end']}", f"Duration (minutes): {event['duration_minutes']:.1f}", f"Severity: {event['severity']}", f"Confidence: {event['confidence']}", "", "Description:", event["description"], "", "Evidence:"]
    lines += [f"- {x}" for x in event["evidence"]]
    lines += ["", "Limitations:", event["limitations"], "", "This is a rule-based prototype flag, not a confirmed field diagnosis."]
    return "\n".join(lines)
