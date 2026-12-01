# PipeGuard synthetic demonstration guide

## Purpose

This walkthrough explains what the bundled demonstration dataset is designed to show. It is entirely synthetic and is not a record from HIAL, Ladakh, or a real Ice Stupa installation.

## Run the demonstration

1. Open the deployed Streamlit application or run `streamlit run app.py` locally.
2. Leave the sidebar upload control empty. PipeGuard will load `data/sample_telemetry.csv`.
3. Confirm that the source badge says **SYNTHETIC DEMONSTRATION DATA**.
4. Open **System overview** to see the active dataset summary and flagged event register.
5. Open **Telemetry monitor** and inspect flow, ambient temperature, and water temperature separately.
6. Open **Incident investigation** and select each event to review the evidence, first/last flagged samples, surrounding readings, and diagnostic limitations.
7. Open **Telemetry reliability** to inspect completeness, timestamp integrity, inferred sampling cadence, and broad value plausibility.
8. Open **Sensor integrity** to review missing values, duplicates, gaps, range checks, and constant signals.
9. Open **Data Lab** to review the active dataset's screening summary and the six-case synthetic rule benchmark. Upload a CSV from the sidebar to analyse your own permitted export. The benchmark remains a separate synthetic software check; it does not score your uploaded file against ground-truth labels.\n10. Download the sample CSV or blank template from the sidebar to inspect the input contract.

## What the bundled scenario illustrates

The small sample file deliberately contains three different patterns:

- A cold-context low-flow interval while the valve is reported open.
- A low-flow interval while the valve is reported open but the configured cold-condition trigger is absent.
- Non-trivial flow while the logged valve state is reported closed.

The sample also contains irregular observation intervals to demonstrate why a timeline should be interpreted alongside sampling cadence. These patterns are demonstrations of rule behaviour, not claims about actual failure frequency or operating conditions.

## How to discuss the results

Use language such as:

- "The rule flags a cold-context flow interruption for operator review."
- "The available channels do not distinguish freezing from blockage, supply loss, valve malfunction, or instrumentation error."
- "The first and last flagged samples bound the observed episode; the true onset and resolution may fall between samples."
- "The reliability index is a transparent screening score, not a probability of sensor accuracy or a physical system-health score."

Avoid saying:

- "PipeGuard detects frozen pipes."
- "The reliability score proves the data is accurate."
- "These are HIAL readings."
- "The thresholds are validated for Ladakh."

## Replacing the sample with an actual export

Use the sidebar **Import telemetry CSV** control. The file must contain the five required fields:

```csv
timestamp,ambient_temp,water_temp,flow_rate,valve_state
2026-01-01T10:00:00Z,-8,0.5,2.4,open
2026-01-01T10:05:00Z,-9,0.3,2.1,open
```

Use one consistent flow-rate unit throughout the file and document it. Timestamps should include an unambiguous timezone where possible. The current prototype does not infer flow units, sensor locations, or whether valve state is commanded or physically measured. Do not upload operational data unless you have permission to do so.


## Data Lab interpretation

The Data Lab's uploaded-dataset section reports screening observations and event patterns from the active CSV. Its separate six-case benchmark checks whether the current deterministic rules match six hand-authored expected outcomes. The displayed precision, recall and F1 are benchmark-only values; they are not model accuracy on the uploaded dataset or field data. The uploaded file has no ground-truth labels, so the app cannot calculate its diagnostic accuracy.
