import pandas as pd

from engine.telemetry import load_telemetry, validate_telemetry
from engine.diagnostics import detect_events


def frame(rows):
    return load_telemetry(pd.DataFrame(
        rows,
        columns=["timestamp", "ambient_temp", "water_temp", "flow_rate", "valve_state"],
    ))


def test_detects_cold_flow_interruption():
    df = frame([
        ["2026-01-01T00:00:00Z", -8, 0.5, 0, "open"],
        ["2026-01-01T00:05:00Z", -9, 0.2, 0, "open"],
    ])
    events = detect_events(df)
    assert len(events) == 1
    assert events[0]["code"] == "cold_flow_interruption"
    assert events[0]["sample_count"] == 2


def test_warm_flow_stop_is_not_labelled_as_freeze():
    df = frame([["2026-01-01T00:00:00Z", 5, 4, 0, "open"]])
    assert detect_events(df)[0]["code"] == "valve_flow_mismatch"


def test_detects_flow_while_closed():
    df = frame([["2026-01-01T00:00:00Z", 5, 4, 2, "closed"]])
    assert detect_events(df)[0]["code"] == "flow_when_closed"


def test_empty_input():
    assert detect_events(frame([])) == []


def test_missing_columns_raise():
    try:
        load_telemetry(pd.DataFrame({"timestamp": []}))
    except ValueError as exc:
        assert "Missing required columns" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_quality_flags_duplicate_timestamp():
    df = frame([
        ["2026-01-01T00:00:00Z", 1, 2, 1, "open"],
        ["2026-01-01T00:00:00Z", 1, 2, 1, "open"],
    ])
    assert any(issue["check"] == "duplicate_timestamp" for issue in validate_telemetry(df))


def test_long_sampling_gap_splits_two_episodes():
    rows = [
        ["2026-01-01T00:00:00Z", -8, 0.5, 0, "open"],
        ["2026-01-01T00:01:00Z", -8, 0.5, 0, "open"],
        ["2026-01-01T00:02:00Z", -8, 0.5, 0, "open"],
        ["2026-01-01T01:00:00Z", -8, 0.5, 0, "open"],
        ["2026-01-01T01:01:00Z", -8, 0.5, 0, "open"],
        ["2026-01-01T01:02:00Z", -8, 0.5, 0, "open"],
    ]
    events = detect_events(frame(rows))
    assert len(events) == 2
    assert [event["sample_count"] for event in events] == [3, 3]


def test_missing_or_invalid_timestamps_are_not_used_for_event_replay():
    df = frame([
        ["not-a-time", -8, 0.5, 0, "open"],
        ["2026-01-01T00:00:00Z", -8, 0.5, 0, "open"],
    ])
    events = detect_events(df)
    assert len(events) == 1
    assert events[0]["sample_count"] == 1


def test_unrecognised_valve_state_is_not_assumed_open_or_closed():
    df = frame([["2026-01-01T00:00:00Z", -8, 0.5, 0, "unknown"]])
    assert detect_events(df) == []


def test_infinite_flow_is_treated_as_missing_not_an_event():
    df = frame([["2026-01-01T00:00:00Z", -8, 0.5, float("inf"), "open"]])
    assert pd.isna(df.loc[0, "flow_rate"])
    assert detect_events(df) == []


def test_headers_are_case_and_whitespace_tolerant():
    raw = pd.DataFrame({
        " Timestamp ": ["2026-01-01T00:00:00Z"],
        "AMBIENT_TEMP": [-8],
        "Water_Temp": [0.5],
        "Flow_Rate": [0],
        "Valve_State": ["OPEN"],
    })
    df = load_telemetry(raw)
    assert list(df.columns) == ["timestamp", "ambient_temp", "water_temp", "flow_rate", "valve_state"]
    assert df.loc[0, "valve_state"] == "open"


def test_duplicate_normalised_headers_raise():
    raw = pd.DataFrame([[1, 2, 3, 4, 5, 6]], columns=[
        "timestamp", " Timestamp ", "ambient_temp", "water_temp", "flow_rate", "valve_state"
    ])
    try:
        load_telemetry(raw)
    except ValueError as exc:
        assert "ambiguous" in str(exc)
    else:
        raise AssertionError("Expected duplicate normalised headers to raise")
