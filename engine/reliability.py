"""Transparent screening metrics for telemetry dataset reliability.

The index is a data-quality screening aid, not a probability that a sensor is
correct or that the physical system is healthy. Thresholds are generic and
must be reviewed against the site's instrumentation and sampling plan.
"""
from __future__ import annotations

import pandas as pd

from engine.telemetry import REQUIRED

RANGES = {
    "ambient_temp": (-80.0, 60.0),
    "water_temp": (-10.0, 100.0),
    "flow_rate": (0.0, 1000.0),
}


def assess_reliability(df: pd.DataFrame) -> dict:
    """Return component scores, transparent counts, and review flags."""
    n = len(df)
    if n == 0:
        return {
            "score": None, "grade": "Not assessable", "components": [],
            "issues": ["No records are available for assessment."],
            "metrics": {"records": 0},
        }

    issues = []
    component_scores = []

    # Completeness: proportion of required cells populated after parsing.
    available = [c for c in REQUIRED if c in df.columns]
    missing_cells = sum(int(df[c].isna().sum()) for c in available)
    invalid_valve_states = int((df["valve_state"].notna() & ~df["valve_state"].isin(["open", "closed"])).sum())
    missing_cells += invalid_valve_states
    total_cells = n * len(REQUIRED)
    completeness = 100.0 * (1.0 - missing_cells / total_cells) if total_cells else None
    component_scores.append(("Completeness", completeness, 0.40,
                             f"{missing_cells} missing/unparseable required cell(s) out of {total_cells}."))

    # Timestamp integrity combines parseable timestamps and duplicate rows.
    valid_ts = df["timestamp"].dropna()
    invalid_ts = n - len(valid_ts)
    duplicate_mask = df["timestamp"].notna() & df["timestamp"].duplicated(keep=False)
    duplicate_rows = int(duplicate_mask.sum())
    timestamp_integrity = 100.0 * (1.0 - (invalid_ts + duplicate_rows) / n)
    timestamp_integrity = max(0.0, timestamp_integrity)
    component_scores.append(("Timestamp integrity", timestamp_integrity, 0.20,
                             f"{invalid_ts} invalid timestamp row(s); {duplicate_rows} row(s) share duplicate timestamps."))

    # Cadence is assessed from unique, valid timestamps only.
    unique_ts = valid_ts.drop_duplicates().sort_values()
    intervals = unique_ts.diff().dropna().dt.total_seconds()
    if len(intervals) >= 2:
        positive = intervals[intervals > 0]
        if len(positive):
            expected = float(positive.median())
            allowed = max(expected * 2.5, expected + 1.0)
            gap_mask = intervals > allowed
            gap_count = int(gap_mask.sum())
            regular_count = int((intervals <= allowed).sum())
            cadence = 100.0 * regular_count / len(intervals) if len(intervals) else None
            component_scores.append(("Sampling cadence", cadence, 0.30,
                                     f"Median interval {expected:.1f}s; {gap_count} interval(s) exceed {allowed:.1f}s."))
            if gap_count:
                issues.append(f"{gap_count} sampling gap(s) exceed the dataset-derived cadence threshold.")
        else:
            cadence = None
            issues.append("Sampling cadence cannot be assessed because no positive timestamp intervals exist.")
    else:
        cadence = None
        issues.append("Sampling cadence needs at least three unique valid timestamps.")
    
    # Broad plausibility screen. Missing values are scored under completeness.
    range_total = 0
    range_valid = 0
    for col, (low, high) in RANGES.items():
        if col not in df.columns:
            continue
        values = df[col].dropna()
        range_total += len(values)
        range_valid += int(values.between(low, high).sum())
        bad = int((~values.between(low, high)).sum())
        if bad:
            issues.append(f"{col}: {bad} value(s) fall outside broad prototype bounds [{low:g}, {high:g}].")
    range_score = 100.0 * range_valid / range_total if range_total else None
    component_scores.append(("Value plausibility", range_score, 0.10,
                             f"{range_valid} of {range_total} observed numeric values fall within broad prototype bounds."))

    # A constant signal may be a real steady state; report it for review, but
    # do not automatically penalise the score.
    constant_signals = []
    for col in ("ambient_temp", "water_temp", "flow_rate"):
        if col in df.columns and df[col].notna().sum() >= 8 and df[col].nunique(dropna=True) == 1:
            constant_signals.append(col)
            issues.append(f"{col} is constant across available records; verify whether this is expected or a logger/sensor issue.")

    assessable = [(name, score, weight, detail) for name, score, weight, detail in component_scores if score is not None]
    weight_sum = sum(item[2] for item in assessable)
    score = round(sum(item[1] * item[2] for item in assessable) / weight_sum, 1) if weight_sum else None
    if score is None:
        grade = "Not assessable"
    elif score >= 95:
        grade = "Strong"
    elif score >= 85:
        grade = "Good"
    elif score >= 70:
        grade = "Review"
    else:
        grade = "Weak"

    return {
        "score": score,
        "grade": grade,
        "components": [
            {"component": name, "score": round(value, 1) if value is not None else None,
             "weight": weight, "detail": detail}
            for name, value, weight, detail in component_scores
        ],
        "issues": issues,
        "metrics": {
            "records": n,
            "missing_required_cells": missing_cells,
            "invalid_valve_states": invalid_valve_states,
            "invalid_timestamps": invalid_ts,
            "duplicate_timestamp_rows": duplicate_rows,
            "constant_signals": constant_signals,
            "sampling_interval_seconds": round(expected, 1) if len(intervals) >= 2 and len(positive) else None,
            "sampling_gaps": gap_count if len(intervals) >= 2 and len(positive) else None,
        },
    }
