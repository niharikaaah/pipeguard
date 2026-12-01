# PipeGuard

PipeGuard reviews timestamped telemetry from Ice Stupa pipeline systems, checking data integrity and flagging operational patterns so teams can reconstruct what happened around a possible interruption.

**Source code:** [GitHub repository](https://github.com/niharikaaah/pipeguard)


## Scope

PipeGuard is an independent research prototype. The bundled dataset is synthetic, the thresholds are illustrative and uncalibrated, and the tool has not been field-validated or deployed by HIAL. It does not control equipment or identify a confirmed physical root cause.

## What the demo shows

The app opens with a bundled synthetic dataset, so a reviewer can explore it immediately without preparing a CSV.

- System overview and event register
- Flow, ambient-temperature and water-temperature timelines
- Incident investigation with surrounding readings, evidence and diagnostic limitations
- Telemetry reliability screening with component-level explanations
- Data Lab for CSV upload, dataset screening, event results and a synthetic rule benchmark
- Sensor-integrity checks and downloadable reports

The included scenario illustrates three rule-based patterns: cold-context low flow while the valve is reported open, low flow without the cold-context trigger, and flow reported while the valve is reported closed. These are indicators for review, not diagnoses.

## Run locally

Python 3.11 is recommended.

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
| `flow_rate` | Flow rate in one consistent, documented unit | `2.35` |
| `valve_state` | Logged valve state (`open` / `closed`) | `open` |

Column matching is case- and whitespace-tolerant. Missing required columns and malformed CSV input are reported as user-facing errors. PipeGuard does not infer flow units or whether valve state is commanded or physically measured.

## Telemetry reliability screening

The reliability workspace reports a screening index from 0–100 based on completeness (40%), timestamp integrity (20%), sampling cadence (30%), and broad value plausibility (10%). If a component cannot be assessed, the remaining component weights are renormalised. Constant signals are surfaced for review but are not automatically penalised because a genuinely steady condition can produce a constant reading.

The index is **not** a probability of sensor accuracy, a certification of data quality, or a measure of physical system health. Cadence is inferred from the dataset's median positive interval, and range bounds are generic prototype bounds. Review the component breakdown and observations rather than relying on the headline number alone.

## Diagnostic logic

1. **Cold-context flow interruption:** flow is at/below the configured low-flow threshold while the valve is reported open and either ambient or water temperature crosses a configured cold threshold.
2. **Valve/flow mismatch:** flow is low while the valve is reported open, without the cold-context condition.
3. **Flow while closed:** flow is reported while the valve is reported closed.

These patterns cannot uniquely identify a frozen pipe, blockage, burst, upstream supply interruption, valve fault or sensor fault. Pressure, actual valve-position feedback, sensor placement, system topology and field inspection would improve diagnosis. Prototype thresholds are defined in `engine/diagnostics.py` and must not be applied to a real installation without operator review.

## Automated checks

GitHub Actions runs syntax checks and the test suite on pushes to `main` and pull requests targeting `main`. The workflow is defined in `.github/workflows/tests.yml`.

## Run tests

```bash
python -m pytest -q
```

## Research and project rationale

Read [why I chose PipeGuard, the research behind the idea, and the sources consulted](docs/research_and_project_rationale.md).

## Project structure

```text
pipeguard/
├── app.py
├── requirements.txt
├── README.md
├── engine/
│   ├── telemetry.py
│   ├── diagnostics.py
│   └── reliability.py
├── data/
│   └── sample_telemetry.csv
├── tests/
├── docs/
│   ├── methodology.md
│   ├── demo_walkthrough.md
│   └── technical_brief.md
└── .github/workflows/tests.yml
```

## Next validation steps

- Confirm actual sensor names, units, sampling cadence, timestamp conventions and valve-state semantics with field operators.
- Add pressure and actual valve-position feedback if those channels exist.
- Calibrate thresholds against operator-reviewed historical incidents and normal-operation periods.
- Measure false-positive and false-negative rates against labelled data before any operational use.

## Acknowledgement

This is an independent student prototype inspired by published work on artificial ice reservoirs and operational monitoring. It is not affiliated with, endorsed by, or deployed by HIAL or any Ice Stupa operator.
