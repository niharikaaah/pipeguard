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
