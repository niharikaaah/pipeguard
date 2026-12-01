# PipeGuard: methodology and assumptions

## Objective

Provide a transparent, reproducible workflow for reviewing timestamped telemetry and identifying intervals that merit operator investigation.

## Processing pipeline

1. Validate required columns and parse timestamps.
2. Convert numeric signals and normalise common valve-state encodings.
3. Sort records chronologically.
4. Run data-quality checks independently of event detection.
5. Apply deterministic pattern rules and group adjacent flagged records into event episodes. A sufficiently long inferred sampling gap starts a new episode even if the rule is active on both sides.
6. Present the surrounding timeline, evidence, and explicit diagnostic limitations.

## Reliability screening assumptions

- Completeness is calculated over the five required fields after parsing.
- Timestamp integrity is reduced by unparseable timestamps and rows participating in duplicate timestamps.
- Sampling cadence uses the median positive interval between unique, valid timestamps; intervals above max(2.5 × median, median + 1 second) are flagged. This is a dataset-derived heuristic, not a site requirement.
- Broad value bounds are generic plausibility screens, not operational limits.
- Constant numeric signals are surfaced for review but are not automatically penalised because steady physical conditions are possible.
- Component weights are completeness 40%, timestamp integrity 20%, cadence 30%, and value plausibility 10%. Unassessable components are omitted and remaining weights renormalised.

## Assumptions

- One row represents one sample at a timestamp. Column names are matched case-insensitively after trimming whitespace and a UTF-8 byte-order mark.\n- Infinite numeric values are treated as missing/unusable. Unrecognised valve states are not assumed to mean open or closed.
- Temperature fields are in degrees Celsius.
- Flow-rate units are consistent within a file but are not assumed to be L/s or any other specific unit.
- `valve_state` represents a logged/commanded state, not necessarily measured physical valve position.\n- Event start and end are the first and last flagged sample timestamps. Actual onset and resolution may occur between samples; the observed span is not proof that a fault persisted continuously.
- Prototype thresholds are illustrative and not operational setpoints.

## Why not claim root cause?

The same observed low-flow pattern can result from multiple physical or instrumentation causes. With only ambient temperature, water temperature, flow rate and commanded valve state, a unique cause is generally not identifiable. PipeGuard therefore reports evidence-backed event patterns and what further evidence would be needed.

## Validation required before field use

- Confirm instrumentation, sensor placement, units, timestamps/time zones, and sampling intervals.
- Obtain operator-reviewed incident histories and normal-operation periods.
- Tune thresholds per site and season.
- Measure false-positive and false-negative rates against labelled events.
- Review all recommendations with the responsible field engineer.\n- Test the import pipeline against representative malformed, incomplete, duplicate, and irregularly sampled files.


## Synthetic diagnostic benchmark

`engine/benchmark.py` defines six labelled, hand-authored scenarios covering the three event rules, normal flow, a missing flow value, and an unrecognised valve state. It reports event-code precision, recall, F1, and exact scenario match. The benchmark is intended to catch regressions in the implementation against its own stated rules. Because the cases are authored from those rules and are not independent field observations, the scores must not be described as real-world model accuracy.

## Data Lab uploads

The Data Lab uses the existing CSV ingestion pipeline and required schema. It presents a screening index, quality observations, detected event episodes, and downloadable results for the currently active dataset. The screening index is a heuristic based on completeness, timestamp integrity, sampling cadence, and broad value plausibility; it is not sensor accuracy or diagnostic accuracy.
