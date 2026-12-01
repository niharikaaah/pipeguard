import pandas as pd

from engine.telemetry import load_telemetry
from engine.reliability import assess_reliability


def make_frame(rows):
    return load_telemetry(pd.DataFrame(
        rows,
        columns=["timestamp", "ambient_temp", "water_temp", "flow_rate", "valve_state"],
    ))


def test_complete_regular_dataset_scores_strong():
    df = make_frame([
        ["2026-01-01T00:00:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:01:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:02:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:03:00Z", -4, 2, 1.2, "open"],
    ])
    result = assess_reliability(df)
    assert result["score"] == 100.0
    assert result["grade"] == "Strong"


def test_missing_values_reduce_completeness():
    df = make_frame([
        ["2026-01-01T00:00:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:01:00Z", None, 2, 1.2, "open"],
        ["2026-01-01T00:02:00Z", -4, 2, 1.2, "open"],
    ])
    result = assess_reliability(df)
    completeness = next(x for x in result["components"] if x["component"] == "Completeness")
    assert completeness["score"] < 100


def test_large_gap_is_reported():
    df = make_frame([
        ["2026-01-01T00:00:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:01:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:02:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T01:00:00Z", -4, 2, 1.2, "open"],
    ])
    result = assess_reliability(df)
    assert result["metrics"]["sampling_gaps"] == 1


def test_constant_signal_is_advisory_not_score_penalty():
    rows = [[f"2026-01-01T00:{i:02d}:00Z", -4, 2, 1.2, "open"] for i in range(8)]
    result = assess_reliability(make_frame(rows))
    assert "ambient_temp" in result["metrics"]["constant_signals"]
    assert result["score"] == 100.0


def test_empty_dataset_is_not_assessable():
    result = assess_reliability(make_frame([]))
    assert result["score"] is None
    assert result["grade"] == "Not assessable"


def test_unrecognised_valve_state_reduces_completeness():
    df = make_frame([
        ["2026-01-01T00:00:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:01:00Z", -4, 2, 1.2, "unknown"],
        ["2026-01-01T00:02:00Z", -4, 2, 1.2, "open"],
    ])
    result = assess_reliability(df)
    assert result["metrics"]["invalid_valve_states"] == 1
    assert result["score"] < 100


def test_infinite_numeric_value_is_counted_as_missing_and_not_plausible():
    df = make_frame([
        ["2026-01-01T00:00:00Z", -4, 2, float("inf"), "open"],
        ["2026-01-01T00:01:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:02:00Z", -4, 2, 1.2, "open"],
    ])
    assert pd.isna(df.loc[0, "flow_rate"])
    result = assess_reliability(df)
    assert result["metrics"]["missing_required_cells"] == 1
    assert result["score"] < 100


def test_invalid_timestamp_is_reported_in_reliability_metrics():
    df = make_frame([
        ["not-a-time", -4, 2, 1.2, "open"],
        ["2026-01-01T00:01:00Z", -4, 2, 1.2, "open"],
        ["2026-01-01T00:02:00Z", -4, 2, 1.2, "open"],
    ])
    result = assess_reliability(df)
    assert result["metrics"]["invalid_timestamps"] == 1
    assert result["score"] < 100
