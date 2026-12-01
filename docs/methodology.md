# PipeGuard: methodology and assumptions

## Objective

Provide a transparent, reproducible workflow for reviewing timestamped telemetry and identifying intervals that merit operator investigation.

## Processing pipeline

1. Validate required columns and parse timestamps.
2. Convert numeric signals and normalise common valve-state encodings.
3. Sort records chronologically.
4. Run data-quality checks independently of event detection.
5. Apply deterministic pattern rules and group adjacent flagged records into event intervals.
6. Present the surrounding timeline, evidence, and explicit diagnostic limitations.

## Reliability screening assumptions

- Completeness is calculated over the five required fields after parsing.
- Timestamp integrity is reduced by unparseable timestamps and rows participating in duplicate timestamps.
- Sampling cadence uses the median positive interval between unique, valid timestamps; intervals above max(2.5 × median, median + 1 second) are flagged. This is a dataset-derived heuristic, not a site requirement.
- Broad value bounds are generic plausibility screens, not operational limits.
- Constant numeric signals are surfaced for review but are not automatically penalised because steady physical conditions are possible.
- Component weights are completeness 40%, timestamp integrity 20%, cadence 30%, and value plausibility 10%. Unassessable components are omitted and remaining weights renormalised.

## Assumptions

- One row represents one sample at a timestamp.
- Temperature fields are in degrees Celsius.
- Flow-rate units are consistent within a file but are not assumed to be L/s or any other specific unit.
- `valve_state` represents a logged/commanded state, not necessarily measured physical valve position.
- Prototype thresholds are illustrative and not operational setpoints.

## Why not claim root cause?

The same observed low-flow pattern can result from multiple physical or instrumentation causes. With only ambient temperature, water temperature, flow rate and commanded valve state, a unique cause is generally not identifiable. PipeGuard therefore reports evidence-backed event patterns and what further evidence would be needed.

## Validation required before field use

- Confirm instrumentation, sensor placement, units, timestamps/time zones, and sampling intervals.
- Obtain operator-reviewed incident histories and normal-operation periods.
- Tune thresholds per site and season.
- Measure false-positive and false-negative rates against labelled events.
- Review all recommendations with the responsible field engineer.
