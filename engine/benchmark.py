"""Small, explicit synthetic benchmark for PipeGuard's rule engine.

These hand-authored cases exercise the implemented rules. They are not an
independent validation set and must never be presented as field accuracy.
"""
from __future__ import annotations

import pandas as pd

from engine.telemetry import load_telemetry
from engine.diagnostics import detect_events

CASES = [
    {
        "case_id": "PG-B01",
        "description": "Cold context, low flow, valve open",
        "row": ["2026-01-01T00:00:00Z", -8.0, 0.5, 0.0, "open"],
        "expected": {"cold_flow_interruption"},
    },
    {
        "case_id": "PG-B02",
        "description": "Warm context, low flow, valve open",
        "row": ["2026-01-01T00:01:00Z", 5.0, 4.0, 0.0, "open"],
        "expected": {"valve_flow_mismatch"},
    },
    {
        "case_id": "PG-B03",
        "description": "Flow reported while valve closed",
        "row": ["2026-01-01T00:02:00Z", 5.0, 4.0, 2.0, "closed"],
        "expected": {"flow_when_closed"},
    },
    {
        "case_id": "PG-B04",
        "description": "Normal open-valve flow",
        "row": ["2026-01-01T00:03:00Z", 5.0, 4.0, 2.0, "open"],
        "expected": set(),
    },
    {
        "case_id": "PG-B05",
        "description": "Missing flow reading",
        "row": ["2026-01-01T00:04:00Z", -8.0, 0.5, None, "open"],
        "expected": set(),
    },
    {
        "case_id": "PG-B06",
        "description": "Unrecognised valve state",
        "row": ["2026-01-01T00:05:00Z", -8.0, 0.5, 0.0, "unknown"],
        "expected": set(),
    },
]

COLUMNS = ["timestamp", "ambient_temp", "water_temp", "flow_rate", "valve_state"]


def run_benchmark() -> dict:
    """Evaluate event-code predictions against the benchmark's authored labels."""
    rows = []
    tp = fp = fn = 0
    exact_matches = 0

    for case in CASES:
        frame = load_telemetry(pd.DataFrame([case["row"]], columns=COLUMNS))
        predicted = {event["code"] for event in detect_events(frame)}
        expected = set(case["expected"])
        case_tp = len(predicted & expected)
        case_fp = len(predicted - expected)
        case_fn = len(expected - predicted)
        tp += case_tp
        fp += case_fp
        fn += case_fn
        exact = predicted == expected
        exact_matches += int(exact)
        rows.append({
            "Case": case["case_id"],
            "Scenario": case["description"],
            "Expected labels": ", ".join(sorted(expected)) or "No event",
            "Predicted labels": ", ".join(sorted(predicted)) or "No event",
            "Result": "PASS" if exact else "FAIL",
        })

    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if precision + recall else 0.0

    return {
        "cases": pd.DataFrame(rows),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision * 100, 1),
        "recall": round(recall * 100, 1),
        "f1": round(f1 * 100, 1),
        "exact_match_rate": round(exact_matches / len(CASES) * 100, 1),
        "case_count": len(CASES),
        "passed_cases": exact_matches,
        "scope": "Self-authored synthetic rule-check cases; not independent or field validation.",
    }
}