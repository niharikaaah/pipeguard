import pandas as pd

REQUIRED = ["timestamp", "ambient_temp", "water_temp", "flow_rate", "valve_state"]

def load_telemetry(data: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED if c not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    df = data[REQUIRED].copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    for col in ["ambient_temp", "water_temp", "flow_rate"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["valve_state"] = df["valve_state"].astype("string").str.strip().str.lower()
    df.loc[df["valve_state"].isin(["1", "true", "open", "on"]), "valve_state"] = "open"
    df.loc[df["valve_state"].isin(["0", "false", "closed", "off"]), "valve_state"] = "closed"
    return df.sort_values("timestamp", kind="stable").reset_index(drop=True)

def validate_telemetry(df: pd.DataFrame) -> list[dict]:
    issues = []
    def add(code, severity, row, detail):
        issues.append({"check": code, "severity": severity, "row": row, "detail": detail})
    for col in REQUIRED:
        n = int(df[col].isna().sum())
        if n:
            add("missing_values", "warning", "all", f"{col}: {n} missing or unparseable value(s)")
    invalid_valve = df["valve_state"].notna() & ~df["valve_state"].isin(["open", "closed"])
    for idx in df.index[invalid_valve]:
        add("invalid_valve_state", "warning", int(idx), f"Unrecognised valve state: {df.loc[idx, 'valve_state']}")
    dup = df["timestamp"].duplicated(keep=False)
    for idx in df.index[dup]:
        add("duplicate_timestamp", "warning", int(idx), "Timestamp is duplicated")
    valid_ts = df["timestamp"].dropna()
    if len(valid_ts) > 2:
        gaps = valid_ts.sort_values().diff().dropna().dt.total_seconds()
        med = gaps.median()
        for idx in gaps[gaps > max(med * 2.5, med + 1)].index:
            add("sampling_gap", "warning", int(idx), f"Sampling interval {gaps.loc[idx]:.0f}s exceeds expected cadence")
    for col, low, high in [("ambient_temp", -80, 60), ("water_temp", -10, 100), ("flow_rate", 0, 1000)]:
        bad = df[col].notna() & ~df[col].between(low, high)
        for idx in df.index[bad]:
            add("out_of_range", "error", int(idx), f"{col}={df.loc[idx,col]} outside prototype sanity range [{low}, {high}]")
    for col in ["ambient_temp", "water_temp", "flow_rate"]:
        if df[col].notna().sum() >= 8 and df[col].nunique(dropna=True) == 1:
            add("constant_signal", "warning", "all", f"{col} is constant across available records; verify sensor/logger")
    return issues
