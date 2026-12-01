"""Explainable, rule-based event flags for timestamped pipeline telemetry.

These rules identify patterns for review. They do not diagnose physical root
causes and must be calibrated before any operational use.
"""
from __future__ import annotations

import pandas as pd

# Illustrative prototype thresholds only; these are not HIAL operating limits.
AMBIENT_COLD_C = -5.0
WATER_COLD_C = 1.0
LOW_FLOW = 0.05
FLOW_PLAUSIBILITY = (0.0, 1000.0)
AMBIENT_PLAUSIBILITY = (-80.0, 60.0)
WATER_PLAUSIBILITY = (-10.0, 100.0)


def _cadence_gap_threshold(timestamps: pd.Series) -> float | None:
    """Infer a conservative gap boundary from at least two positive intervals."""
    unique = timestamps.dropna().drop_duplicates().sort_values()
    intervals = unique.diff().dropna().dt.total_seconds()
    positive = intervals[intervals > 0]
    if len(positive) < 2:
        return None
    median = float(positive.median())
    return max(median * 2.5, median + 1.0)


def detect_events(df: pd.DataFrame) -> list[dict]:
    """Detect event patterns and split episodes across inactive rows or long gaps."""
    if df.empty:
        return []

    d = df.copy().sort_values("timestamp", kind="stable", na_position="last").reset_index(drop=True)
    # A timestamp is essential to reconstruct an event in time.
    d = d[d["timestamp"].notna()].reset_index(drop=True)
    if d.empty:
        return []

    flow_valid = d["flow_rate"].between(*FLOW_PLAUSIBILITY)
    ambient_valid = d["ambient_temp"].between(*AMBIENT_PLAUSIBILITY)
    water_valid = d["water_temp"].between(*WATER_PLAUSIBILITY)
    low_flow = flow_valid & d["flow_rate"].le(LOW_FLOW)
    valve_open = d["valve_state"].eq("open")
    valve_closed = d["valve_state"].eq("closed")
    cold_context = (
        (ambient_valid & d["ambient_temp"].le(AMBIENT_COLD_C))
        | (water_valid & d["water_temp"].le(WATER_COLD_C))
    )

    rules = [
        (
            "cold_flow_interruption",
            "Cold-condition flow interruption",
            low_flow & valve_open & cold_context,
            "high",
            "possible",
            "Flow is at/below the prototype low-flow threshold while the valve is reported open and at least one valid temperature signal is at/below its configured cold threshold.",
            "This does not prove ice formation or locate an obstruction. Possible explanations include a frozen line, blocked nozzle, upstream supply loss, valve malfunction, or faulty sensor/logger. Confirm with pressure, actual valve-position feedback and field inspection.",
        ),
        (
            "valve_flow_mismatch",
            "Valve/flow state mismatch",
            low_flow & valve_open & ~cold_context,
            "medium",
            "possible",
            "Flow is at/below the prototype low-flow threshold while the valve is reported open, without a valid cold-condition trigger.",
            "Could reflect supply interruption, obstruction, valve fault, sensor fault or an unsuitable threshold; this is not a root-cause diagnosis.",
        ),
        (
            "flow_when_closed",
            "Flow reported while valve closed",
            flow_valid & d["flow_rate"].gt(LOW_FLOW) & valve_closed,
            "medium",
            "possible",
            "Non-trivial flow is recorded while the logged valve state is reported closed.",
            "Could be leakage, delayed flow response, incorrect state logging or flowmeter error. Confirm actual valve position, system topology and sensor calibration.",
        ),
    ]

    gap_threshold = _cadence_gap_threshold(d["timestamp"])
    time_gaps = d["timestamp"].diff().dt.total_seconds()
    gap_break = time_gaps.gt(gap_threshold) if gap_threshold is not None else pd.Series(False, index=d.index)

    events: list[dict] = []
    for code, title, raw_mask, severity, confidence, description, limitations in rules:
        active = raw_mask.fillna(False).astype(bool)
        # A long telemetry gap breaks an episode even when both sides are flagged.
        starts = active & (~active.shift(1, fill_value=False) | gap_break.fillna(False))
        groups = starts.cumsum()
        for group_id in groups[active].unique():
            rows = d.loc[active & groups.eq(group_id)]
            if rows.empty:
                continue
            start = rows["timestamp"].iloc[0]
            end = rows["timestamp"].iloc[-1]
            evidence = [
                f"{len(rows)} flagged sample(s) in this episode",
                f"Minimum recorded flow: {rows['flow_rate'].min():.3f}",
                f"Maximum recorded flow: {rows['flow_rate'].max():.3f}",
            ]
            if rows["ambient_temp"].notna().any():
                evidence.append(f"Ambient temperature range: {rows['ambient_temp'].min():.1f} to {rows['ambient_temp'].max():.1f} °C")
            if rows["water_temp"].notna().any():
                evidence.append(f"Water temperature range: {rows['water_temp'].min():.1f} to {rows['water_temp'].max():.1f} °C")
            events.append({
                "event_id": "",  # assigned after chronological sorting
                "code": code,
                "title": title,
                "severity": severity,
                "confidence": confidence,
                "start": start,
                "end": end,
                "duration_minutes": (end - start).total_seconds() / 60.0,
                "sample_count": int(len(rows)),
                "description": description,
                "evidence": evidence,
                "limitations": limitations,
                "boundary_note": "Times mark the first and last flagged samples. The true onset and resolution may lie between samples; the displayed span is not proof of continuous physical failure.",
            })

    events.sort(key=lambda event: (event["start"], event["code"]))
    for index, event in enumerate(events, start=1):
        event["event_id"] = f"EVT-{index:03d}"
    return events


def summarize_event(event: dict) -> str:
    """Create a plain-text evidence report for one flagged episode."""
    lines = [
        f"PipeGuard event report: {event['event_id']}",
        f"Event: {event['title']}",
        f"Rule: {event['code']}",
        f"First flagged sample: {event['start']}",
        f"Last flagged sample: {event['end']}",
        f"Observed sample span (minutes): {event['duration_minutes']:.1f}",
        f"Flagged samples: {event.get('sample_count', 'not recorded')}",
        f"Severity: {event['severity']}",
        f"Confidence: {event['confidence']}",
        "",
        "Description:",
        event["description"],
        "",
        "Evidence:",
    ]
    lines += [f"- {item}" for item in event["evidence"]]
    lines += [
        "",
        "Boundary interpretation:",
        event.get("boundary_note", "Event boundaries are based on flagged sample timestamps."),
        "",
        "Limitations:",
        event["limitations"],
        "",
        "This is a rule-based prototype flag, not a confirmed field diagnosis.",
    ]
    return "\n".join(lines)
