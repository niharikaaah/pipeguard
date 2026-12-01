"""Telemetry ingestion and deterministic data-quality checks.

Input is a CSV-like DataFrame. Column names are normalised conservatively;
unknown columns are ignored and the five required signals are retained.
"""
from __future__ import annotations

import math
import pandas as pd

REQUIRED = ["timestamp", "ambient_temp", "water_temp", "flow_rate", "valve_state"]
NUMERIC = ["ambient_temp", "water_temp", "flow_rate"]
RANGES = {
    "ambient_temp": (-80.0, 60.0),
    "water_temp": (-10.0, 100.0),
    "flow_rate": (0.0, 1000.0),
}


def _normalise_columns(data: pd.DataFrame) -> pd.DataFrame:
    """Strip BOM/whitespace and make column matching case-insensitive."""
    df = data.copy()
    names = [str(c).replace("\ufeff", "").strip().lower().replace(" ", "_") for c in df.columns]
    if len(names) != len(set(names)):
        duplicates = sorted({name for name in names if names.count(name) > 1})
        raise ValueError("Column names become ambiguous after normalisation: " + ", ".join(duplicates))
    df.columns = names
    return df


def load_telemetry(data: pd.DataFrame) -> pd.DataFrame:
    """Validate schema, parse fields, normalise valve states, and sort by time."""
    if not isinstance(data, pd.DataFrame):
        raise TypeError("Telemetry input must be a pandas DataFrame.")
    df = _normalise_columns(data)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    df = df[REQUIRED].copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], format="mixed", errors="coerce", utc=True)
    for col in NUMERIC:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        # Infinite values are unusable measurements, not extreme valid readings.
        df.loc[~df[col].map(lambda x: pd.isna(x) or math.isfinite(float(x))), col] = float("nan")

    state = df["valve_state"].astype("string").str.strip().str.lower()
    state = state.replace({"": pd.NA, "nan": pd.NA, "none": pd.NA, "null": pd.NA})
    state = state.replace({
        "1": "open", "true": "open", "open": "open", "on": "open",
        "0": "closed", "false": "closed", "closed": "closed", "off": "closed",
    })
    df["valve_state"] = state
    return df.sort_values("timestamp", kind="stable", na_position="last").reset_index(drop=True)


def validate_telemetry(df: pd.DataFrame) -> list[dict]:
    """Return row-level and dataset-level quality observations."""
    issues: list[dict] = []

    def add(code: str, severity: str, row, detail: str) -> None:
        issues.append({"check": code, "severity": severity, "row": row, "detail": detail})

    for col in REQUIRED:
        count = int(df[col].isna().sum())
        if count:
            add("missing_values", "warning", "all", f"{col}: {count} missing or unparseable value(s)")

    invalid_valve = df["valve_state"].notna() & ~df["valve_state"].isin(["open", "closed"])
    for idx in df.index[invalid_valve]:
        add("invalid_valve_state", "warning", int(idx), f"Unrecognised valve state: {df.loc[idx, 'valve_state']}")

    valid_times = df["timestamp"].dropna()
    duplicate_mask = df["timestamp"].notna() & df["timestamp"].duplicated(keep=False)
    for idx in df.index[duplicate_mask]:
        add("duplicate_timestamp", "warning", int(idx), "Timestamp is duplicated")

    unique_times = valid_times.drop_duplicates().sort_values()
    intervals = unique_times.diff().dropna().dt.total_seconds()
    positive = intervals[intervals > 0]
    if len(positive) >= 2:
        cadence = float(positive.median())
        threshold = max(cadence * 2.5, cadence + 1.0)
        gap_times = intervals[intervals > threshold]
        for timestamp, seconds in gap_times.items():
            matching_rows = df.index[df["timestamp"].eq(timestamp)].tolist()
            row = int(matching_rows[0]) if matching_rows else "unknown"
            add("sampling_gap", "warning", row, f"Sampling interval {seconds:.0f}s exceeds dataset-derived threshold {threshold:.0f}s")

    for col, (low, high) in RANGES.items():
        bad = df[col].notna() & ~df[col].between(low, high)
        for idx in df.index[bad]:
            add("out_of_range", "error", int(idx), f"{col}={df.loc[idx, col]} outside broad prototype bounds [{low:g}, {high:g}]")

    for col in NUMERIC:
        if df[col].notna().sum() >= 8 and df[col].nunique(dropna=True) == 1:
            add("constant_signal", "warning", "all", f"{col} is constant across available records; verify whether this is expected.")

    return issues
