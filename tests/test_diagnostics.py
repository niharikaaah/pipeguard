import pandas as pd
from engine.telemetry import load_telemetry, validate_telemetry
from engine.diagnostics import detect_events

def frame(rows):
    return load_telemetry(pd.DataFrame(rows, columns=["timestamp","ambient_temp","water_temp","flow_rate","valve_state"]))

def test_detects_cold_flow_interruption():
    df = frame([["2026-01-01T00:00:00Z",-8,0.5,0,"open"],["2026-01-01T00:05:00Z",-9,0.2,0,"open"]])
    events = detect_events(df)
    assert len(events) == 1
    assert events[0]["code"] == "cold_flow_interruption"

def test_does_not_call_warm_flow_stop_a_freeze():
    df = frame([["2026-01-01T00:00:00Z",5,4,0,"open"]])
    assert detect_events(df)[0]["code"] == "valve_flow_mismatch"

def test_detects_flow_while_closed():
    df = frame([["2026-01-01T00:00:00Z",5,4,2,"closed"]])
    assert detect_events(df)[0]["code"] == "flow_when_closed"

def test_empty_input():
    df = frame([])
    assert detect_events(df) == []

def test_missing_columns_raise():
    try:
        load_telemetry(pd.DataFrame({"timestamp": []}))
    except ValueError as exc:
        assert "Missing required columns" in str(exc)
    else:
        raise AssertionError("Expected ValueError")

def test_quality_flags_duplicate_timestamp():
    df = frame([["2026-01-01T00:00:00Z",1,2,1,"open"],["2026-01-01T00:00:00Z",1,2,1,"open"]])
    assert any(x["check"] == "duplicate_timestamp" for x in validate_telemetry(df))
