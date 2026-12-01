# PipeGuard 🧊

**Explainable telemetry integrity checks and operational event replay for Ice Stupa pipeline systems.**

PipeGuard is a research-oriented software prototype that ingests timestamped pipeline telemetry, checks data quality, flags suspicious operating patterns, and reconstructs the evidence around each event.

> **Important:** PipeGuard is not a field-validated HIAL system, does not control valves, and does not prove the physical cause of a fault. The included dataset is synthetic. Thresholds are illustrative and must be calibrated with site operators before any operational use.

## Why this prototype?

Ice Stupa systems depend on reliable water flow and environmental/operational monitoring. Sensor gaps, logger faults, interrupted flow, and inconsistent telemetry can make it difficult to reconstruct what happened during an incident. PipeGuard explores a complementary software layer for telemetry quality assurance and explainable post-event review. It is not intended to duplicate existing automated temperature-based valve control.

## Features

- CSV ingestion with case/whitespace-tolerant schema matching, timestamp parsing, and explicit malformed-file handling.
- Data-quality checks for missing values, duplicate timestamps, sampling gaps, implausible ranges, and constant signals.
- A transparent telemetry reliability screening index with component-level explanations, review observations, and a downloadable assessment.
- Rule-based event flags for cold-context flow interruption, valve/flow mismatch, and flow reported while the valve is closed. Episodes are split across long inferred sampling gaps.
- Event timeline and contextual signal plots, with first/last flagged sample boundaries and an explicit warning that observed sample span is not proof of continuous failure.
- Downloadable event reports and CSV exports.
- Explicit uncertainty and limitations for each diagnostic pattern.

## Quick start

Python 3.10+ is recommended.

```bash
git clone https://github.com/niharikaaah/pipeguard.git
cd pipeguard
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually http://localhost:8501).

## Input CSV schema

| Column | Meaning | Example |
|---|---|---|
| `timestamp` | Timestamp for the record (ISO 8601 recommended) | `2026-01-14T01:05:00Z` |
| `ambient_temp` | Ambient temperature in °C | `-8.0` |
| `water_temp` | Water temperature in °C | `0.4` |
| `flow_rate` | Flow rate in a consistent, user-documented unit | `2.35` |
| `valve_state` | Commanded valve state (`open` / `closed`) | `open` |

All flow-rate values must use the same unit within a dataset. PipeGuard currently does not infer units or calibrate sensor values.

## Telemetry reliability screening

The reliability workspace reports a screening index from 0–100 based on completeness (40%), timestamp integrity (20%), sampling cadence (30%), and broad value plausibility (10%). If a component cannot be assessed, the remaining component weights are renormalised. It also reports constant signals for operator review without automatically penalising them, since a genuinely steady condition can produce a constant reading.

The index is **not** a probability of sensor accuracy, a certification of data quality, or a measure of physical system health. The cadence threshold is inferred from the dataset's median positive interval, and range bounds are generic prototype bounds. Both require review against actual site instrumentation and expected sampling plans. Review the component breakdown and observations rather than relying on the headline number alone.

See [the synthetic demonstration walkthrough](docs/demo_walkthrough.md) for a reviewer-friendly route through the bundled sample and suggested interpretation language.\n\n## Diagnostic logic

1. **Cold-context flow interruption:** flow is at/below the configured low-flow threshold while the valve is reported open and either ambient or water temperature crosses a configured cold threshold.
2. **Valve/flow mismatch:** flow is low while the valve is reported open, without the cold-context condition.
3. **Flow while closed:** non-trivial flow is recorded while the valve is reported closed.

These are *patterns requiring investigation*, not definitive root-cause labels. A cold-context flow interruption may be caused by a frozen line, blocked nozzle, upstream supply loss, valve malfunction, or faulty sensor/logger. Distinguishing these requires additional context such as pressure, actual valve-position feedback, sensor placement, system topology, and field inspection.

Prototype thresholds are in `engine/diagnostics.py`. Do not apply them to a real installation without review by the system operator.

## Automated checks\n\nGitHub Actions runs the test suite on pushes to `main` and pull requests targeting `main`. The workflow is defined in `.github/workflows/tests.yml`.\n\n## Run tests

```bash
python -m pytest -q
```

## Project structure

```text
pipeguard/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── engine/
│   ├── __init__.py
│   ├── telemetry.py
│   ├── diagnostics.py
│   └── reliability.py
├── data/
│   └── sample_telemetry.csv
├── tests/
│   ├── test_diagnostics.py
│   └── test_reliability.py
├── .github/
│   └── workflows/
│       └── tests.yml
└── docs/
    ├── methodology.md
    └── demo_walkthrough.md
```

## Roadmap

- [ ] Confirm real sensor names, units, sampling cadence, and valve-state semantics with field operators.
- [ ] Add pressure and actual valve-position feedback if available.
- [ ] Calibrate thresholds against reviewed historical incidents.
- [ ] Add configurable site profiles and operator-reviewed incident labels.
- [ ] Evaluate false positives/false negatives on labelled data before any operational deployment.

## Acknowledgement and scope

This is an independent student prototype inspired by published work on artificial ice reservoirs and operational monitoring. It is not affiliated with, endorsed by, or deployed by HIAL or any Ice Stupa operator.
