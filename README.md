# PipeGuard

**Telemetry integrity assessment and operational event reconstruction for Ice Stupa-style pipeline data.**

PipeGuard is an independent student-built research prototype that helps a reviewer inspect timestamped telemetry, identify data-quality problems, flag selected flow/valve/temperature patterns, and reconstruct the readings around a possible interruption.

<p align="center">
  <a href="https://pipeguard-xfr9etfmv5gsrgzbyixhie.streamlit.app/"><strong>Open the live demo</strong></a>
  &nbsp;·&nbsp;
  <a href="https://github.com/niharikaaah/pipeguard"><strong>View source code</strong></a>
</p>

[![PipeGuard tests](https://github.com/niharikaaah/pipeguard/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/niharikaaah/pipeguard/actions/workflows/tests.yml)

> **Scope and data notice:** PipeGuard is an independent research prototype. Its bundled demonstration data is synthetic; thresholds and plausibility bounds are illustrative and uncalibrated. It has not been field-validated, is not affiliated with or deployed by HIAL, and does not control equipment or establish a physical root cause. Do not use its outputs as operational instructions.

## Why PipeGuard?

Published Ice Stupa research has documented pipeline-freezing interruptions at a study site and difficulties obtaining continuous discharge measurements because of flowmeter-associated data-logger malfunctions. Public reporting has also described HIAL automation work involving environmental sensors and motorised valves.

PipeGuard explores a narrower complementary software question:

**When a flow interruption or unusual reading appears in a telemetry record, can the available data be checked and the sequence of events reconstructed transparently?**

It is deliberately a telemetry-review tool—not another valve controller, an ice-growth predictor, or an automated fault-diagnosis system.

See [Research and project rationale](docs/research_and_project_rationale.md) for the sources consulted and the reasoning behind the project scope.

## Explore the demo

The app opens with a bundled synthetic scenario, so you can explore the workflow without preparing a file first.

1. **Data Lab (opens first)** — enter records manually, upload your own CSV, or switch to the built-in synthetic dataset; review data-quality screening and rule results.
2. **System overview** — inspect the active dataset, flow history and event register.
3. **Telemetry monitor** — inspect the recorded signals over time.
4. **Incident investigation** — review flagged episodes, surrounding readings, evidence and diagnostic limitations.
5. **Telemetry reliability** — inspect the screening index and its component scores.
6. **Sensor integrity** — review missing, invalid, duplicated or irregular telemetry.
7. **Methodology** — inspect the rules, assumptions and prototype thresholds.

### Quick demo walkthrough

- Open the [hosted app](https://pipeguard-xfr9etfmv5gsrgzbyixhie.streamlit.app/).
- The app opens directly in **Data Lab**, with five synthetic example records already filled into the editable manual-entry table.
- Edit any cell, add or remove rows, then click **Analyse entered telemetry**. The pre-filled values are illustrative only—not real HIAL measurements.
- Alternatively, select **Upload a CSV** or **Use current dataset**.
- Review the six-case synthetic rule benchmark lower down the Data Lab page.
- Try uploading a CSV with the required fields or enter a few records manually.
- Open **Incident investigation** to inspect the evidence for a flagged interval.

The synthetic benchmark is a software regression check against six hand-authored scenarios. A perfect score on those cases is **not** real-world diagnostic accuracy or evidence of performance on HIAL data.

## What it checks

### 1. Telemetry integrity

- Required-column and input validation.
- Missing and unparseable values.
- Invalid or unrecognised valve states.
- Duplicate timestamps and irregular sampling gaps.
- Broad, generic value-plausibility bounds.
- Constant signals surfaced for review without automatically assuming sensor failure.

### 2. Rule-based event indicators

PipeGuard currently flags three patterns:

| Indicator | Observed pattern | What it does *not* prove |
|---|---|---|
| Cold-context flow interruption | Low flow while the valve is reported open and at least one valid temperature is at/below its configured cold threshold | Does not prove a frozen pipe or locate an obstruction |
| Valve/flow state mismatch | Low flow while the valve is reported open without the cold-context trigger | Does not identify supply, valve, blockage or sensor cause |
| Flow reported while closed | Non-trivial flow while the logged valve state is reported closed | Does not prove leakage or a valve defect |

These are indicators for human review, not diagnoses. The same readings can have several physical or instrumentation explanations.

### 3. Transparent telemetry screening

The Data Lab reports a 0–100 screening index using these prototype weights:

| Component | Weight |
|---|---:|
| Completeness | 40% |
| Timestamp integrity | 20% |
| Sampling cadence | 30% |
| Broad value plausibility | 10% |

If a component cannot be assessed, the remaining assessable weights are renormalised. The index is a heuristic for reviewing the dataset; it is **not** a probability of sensor accuracy, a data-quality certification, or a measure of physical system health. See [methodology and assumptions](docs/methodology.md).

## Bring your own telemetry

The app accepts CSV files with these five fields:

| Column | Meaning | Example |
|---|---|---|
| `timestamp` | Date/time of the sample; ISO 8601 recommended | `2026-01-14T01:05:00Z` |
| `ambient_temp` | Ambient temperature in °C | `-8.0` |
| `water_temp` | Water temperature in °C | `0.4` |
| `flow_rate` | Flow rate in one consistent, documented unit | `2.35` |
| `valve_state` | Logged valve state: `open` or `closed` | `open` |

Column matching is case- and whitespace-tolerant. PipeGuard does not infer flow units or whether valve state is commanded or physically measured. Use the in-app CSV template to prepare an export. The bundled sample file is synthetic.

## Run locally

**Requirements:** Python 3.11 recommended.

```bash
git clone https://github.com/niharikaaah/pipeguard.git
cd pipeguard
python -m venv .venv
```

Activate the environment:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

Install dependencies and start the app:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Run the tests

```bash
python -m pytest -q
```

GitHub Actions runs syntax checks and the test suite on pushes to `main` and pull requests targeting `main`.

## Project structure

```text
pipeguard/
├── app.py
├── requirements.txt
├── engine/
│   ├── telemetry.py
│   ├── diagnostics.py
│   ├── reliability.py
│   └── benchmark.py
├── data/
│   └── sample_telemetry.csv
├── tests/
│   ├── test_diagnostics.py
│   ├── test_reliability.py
│   └── test_benchmark.py
├── docs/
│   ├── methodology.md
│   ├── demo_walkthrough.md
│   ├── technical_brief.md
│   └── research_and_project_rationale.md
└── .github/workflows/tests.yml
```

## Current limitations and responsible next steps

- The sample dataset is synthetic; no HIAL telemetry is included.
- Thresholds and broad value bounds are generic prototype assumptions, not calibrated site setpoints.
- Five channels cannot uniquely distinguish freezing, blockage, upstream supply loss, valve malfunction or sensor/logger failure.
- The reliability index is a screening heuristic, not sensor accuracy or system health.
- The six benchmark cases are hand-authored from the rules and are not an independent validation dataset.
- No machine-learning model is trained; the current diagnostic engine is deterministic and intentionally inspectable.

A responsible field-adaptation phase would require operator permission, confirmation of sensor names/units/placement and timestamp conventions, clarification of valve-state semantics, relevant additional channels where available, and anonymised historical data labelled by operators. Thresholds and event definitions would then need calibration and independent evaluation, including false-positive and false-negative analysis.

## Research references

- Balasubramanian, S. et al. (2022). “Influence of Meteorological Conditions on Artificial Ice Reservoir (Icestupa) Evolution.” *Frontiers in Earth Science*. [https://doi.org/10.3389/feart.2021.771342](https://doi.org/10.3389/feart.2021.771342)
- Nüsser, M. et al. (2019). “Socio-hydrology of ‘artificial glaciers’ in Ladakh, India: assessing adaptive strategies in a changing cryosphere.” *Regional Environmental Change*, 19, 1327–1337. [https://doi.org/10.1007/s10113-018-1372-0](https://doi.org/10.1007/s10113-018-1372-0)
- Dev, A. (20 March 2025). “New tech for ice stupas to beat Ladakh water woes.” *The Times of India*. [Read the report](https://timesofindia.indiatimes.com/india/new-tech-for-ice-stupas-to-beat-ladakh-water-woes/amp_articleshow/119228263.cms)
- [HIAL Ice Stupa public website](https://icestupa.hial.edu.in/)

Further context and source notes are in [docs/research_and_project_rationale.md](docs/research_and_project_rationale.md).

---

**Project author:** Niharika Chanda · 2nd Year (3rd Semester) Student  
**Project status:** Independent student research prototype · December 2026  
**Repository:** [github.com/niharikaaah/pipeguard](https://github.com/niharikaaah/pipeguard)
